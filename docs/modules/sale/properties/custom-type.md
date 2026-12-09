---
title: "Пользовательский тип свойства заказа"
description: "Реализация PHP-класса на основе Input\\Base, регистрация через registerInputTypes и серверная проверка значения."
ai_summary: "Пользовательский тип нужен, когда стандартные настройки не задают формат или проверку. Класс наследует Bitrix\\Sale\\Internals\\Input\\Base и реализует getEditHtmlSingle(), getErrorSingle(), getSettings(). Регистрация — событие sale:registerInputTypes с Manager::register()."
tags: [bitrix, sale, properties, custom-type, input, validation]
---

# Пользовательский тип свойства заказа

## Описание

Пользовательский тип задает собственный формат и серверную проверку значения. Для серверной части реализуйте PHP-класс на основе `Bitrix\Sale\Internals\Input\Base` и зарегистрируйте тип через `Bitrix\Sale\Internals\Input\Manager`.

PHP-класс формирует поле и проверяет значение на сервере. Если собственная форма создает редактор через `BX.Sale.Input.Manager`, дополнительно реализуйте клиентский класс; для серверного сценария он не нужен.

Сначала выберите подходящий стандартный тип. Создавайте пользовательский тип, только если стандартные настройки не могут задать формат, проверить значение на сервере или вывести нужный элемент формы. В пользовательском типе код, например `LOYALTY_NUMBER`, становится значением `TYPE` в настройке свойства.

## Границы

- Покрывает: класс на базе `Input\Base`, `getEditHtmlSingle()`, `getErrorSingle()`, `getSettings()`, регистрацию `registerInputTypes` через `Manager::register()`.
- Не покрывает: стандартные типы значений и создание настройки свойства.
- Смежное — `@docs/modules/sale/properties/value-types.md` и `@docs/modules/sale/properties/events.md`.

## Как выбрать

- Стандартный тип задает формат и проверку — пользовательский тип не нужен.
- Нужна своя серверная проверка или элемент формы — класс на базе `Input\Base`.

## Параметры

- `getEditHtmlSingle($name, array $input, $value)` — HTML для одного значения.
- `getErrorSingle(array $input, $value)` — массив ошибок одного значения.
- `getSettings(array $input, $reload)` — описание дополнительных настроек типа.
- `getFilterEditHtml($name, array $input, $value)` — HTML поля в фильтре.

Методы получают `$name` — имя HTML-поля, `$input` — настройки и состояние редактора, `$value` — текущее значение, `$reload` — признак повторной загрузки настроек.

Проверяйте формат непустого значения в `getErrorSingle()`. Обязательность обрабатывайте отдельно через настройку `REQUIRED` и `PropertyValue::checkRequiredValue()`.

## Пример

```php
namespace Local\Sale\Input;

use Bitrix\Sale\Internals\Input\Base;

final class LoyaltyNumber extends Base
{
    public static function getEditHtmlSingle(
        $name,
        array $input,
        $value
    )
    {
        $name = htmlspecialcharsbx((string)$name);
        $value = htmlspecialcharsbx((string)$value);
        $placeholder = htmlspecialcharsbx(
            (string)($input['PLACEHOLDER'] ?? 'AB-123456')
        );
        $attributes = '';
        $booleanAttributes = [
            'DISABLED' => 'disabled',
            'READONLY' => 'readonly',
        ];

        foreach ($booleanAttributes as $settingName => $attributeName)
        {
            $settingValue = $input[$settingName] ?? 'N';
            if ($settingValue === 'Y' || $settingValue === true)
            {
                $attributes .= ' ' . $attributeName;
            }
        }

        $form = (string)($input['FORM'] ?? '');
        if ($form !== '')
        {
            $attributes .= ' form="'
                . htmlspecialcharsbx($form)
                . '"';
        }

        $size = (int)($input['SIZE'] ?? 0);
        if ($size > 0)
        {
            $attributes .= ' size="' . $size . '"';
        }

        return sprintf(
            '<input type="text" name="%s" value="%s" '
                . 'placeholder="%s"%s>',
            $name,
            $value,
            $placeholder,
            $attributes
        );
    }

    public static function getErrorSingle(array $input, $value)
    {
        $value = trim((string)$value);

        if ($value === '')
        {
            return [];
        }

        if (!preg_match('/^[A-Z]{2}-\d{6}$/', $value))
        {
            return [
                'FORMAT' => 'Используйте формат AB-123456',
            ];
        }

        return [];
    }

    public static function getSettings(array $input, $reload)
    {
        return [];
    }
}
```

Регистрация типа:

```php
use Bitrix\Main\Event;
use Bitrix\Main\EventManager;
use Bitrix\Sale\Internals\Input\Manager;
use Local\Sale\Input\LoyaltyNumber;

EventManager::getInstance()->addEventHandler(
    'sale',
    'registerInputTypes',
    static function (Event $event)
    {
        require_once $_SERVER['DOCUMENT_ROOT']
            . '/local/php_interface/lib/Sale/Input/LoyaltyNumber.php';

        Manager::register(
            'LOYALTY_NUMBER',
            [
                'CLASS' => LoyaltyNumber::class,
                'NAME' => 'Номер программы лояльности',
            ]
        );
    }
);
```

Класс и регистрацию разделите по разным файлам: `/local/php_interface/init.php` подключает `/local/php_interface/include/sale_input_types.php`, где находится регистрация. Код `LOYALTY_NUMBER` должен быть уникален во всей системе — не используйте коды встроенных типов.

После регистрации создайте настройку с `TYPE = LOYALTY_NUMBER`, найдите значение в коллекции заказа, заполните через `setValue()`, проверьте `verify()` и сохраните заказ.

## Антипаттерны

### ❌ Объявление класса с пространством имен внутри `init.php`
**Почему плохо:** смешение декларации и исполняемых инструкций усложняет автозагрузку и повторное подключение.
**Как надо:** отдельный файл класса и отдельный файл регистрации.

### ❌ Код типа, совпадающий со встроенным (`STRING`, `DATE`)
**Почему плохо:** переопределение ломает стандартные свойства и другие сценарии проекта.
**Как надо:** уникальный код вида `LOYALTY_NUMBER`.

### ❌ Проверка формата только на клиенте
**Почему плохо:** клиентскую проверку легко обойти, значение попадет в базу без валидации.
**Как надо:** реализовывать `getErrorSingle()` и вызывать `verify()` на сервере.

### ❌ Ожидание автоматической поддержки типа во всех формах
**Почему плохо:** PHP-класс не добавляет тип в интерфейсы, которые используют `BX.Sale.Input.Manager`.
**Как надо:** реализовать клиентский класс и проверить полный цикл в используемом шаблоне.

## Чек-лист

- [ ] Код типа уникален и не совпадает со встроенными?
- [ ] `getErrorSingle()` проверяет формат непустого значения?
- [ ] Регистрация выполняется на каждом запросе через `registerInputTypes`?
- [ ] Класс и регистрация лежат в разных файлах?
- [ ] Для формы с `BX.Sale.Input.Manager` реализован клиентский класс?

## Связанные разделы

- @docs/modules/sale/properties/overview.md — выбор между стандартным и пользовательским типом.
- @docs/modules/sale/properties/value-types.md — форматы стандартных значений.
- @docs/modules/sale/properties/events.md — нормализация значения событием.
