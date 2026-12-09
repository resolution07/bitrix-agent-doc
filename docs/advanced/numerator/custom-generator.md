---
title: "Собственный генератор нумератора"
description: "Добавление генератора в нумератор: регистрация в событии onNumberGeneratorsClassesCollect и реализация методов NumberGenerator."
ai_summary: "Свой генератор регистрируется в событии onNumberGeneratorsClassesCollect и наследуется от \\Bitrix\\Main\\Numerator\\Generator\\NumberGenerator. Класс реализует getConfig, setConfig, getSettingsFields, getTemplateWordsForParse, parseTemplate и validateConfig."
tags: [bitrix, numerator, generators, events, d7]
---

# Собственный генератор нумератора

## Описание

Генератор регистрируют в событии `onNumberGeneratorsClassesCollect`, потому что нумератор формирует динамически список доступных генераторов при инициализации.

Например, добавьте генератор `TimeNumberGenerator` и служебное слово `{TIME}`.

Зарегистрируйте класс генератора в событии `onNumberGeneratorsClassesCollect`. Достаточно указать имя класса — `TimeNumberGenerator`. Метод `onGeneratorClassesCollect` реализован в базовом классе `\Bitrix\Main\Numerator\Generator\NumberGenerator`.

Если генератор должен настраиваться из интерфейса, реализуйте интерфейс `UserConfigurable`. Он включает поля настроек в форму нумератора и позволяет хранить конфигурацию вместе с остальными параметрами. Генератор может обрабатывать не все слова шаблона: остальные оставляют без изменений другие генераторы.

## Границы

- Покрывает: регистрацию генератора в `onNumberGeneratorsClassesCollect`, наследование от `NumberGenerator`, методы `getConfig`, `setConfig`, `parseTemplate`, `validateConfig` и `UserConfigurable`.
- Не покрывает: встроенные генераторы и создание самого нумератора.
- Смежное — `@docs/advanced/numerator/overview.md`; создание нумератора — `@docs/advanced/numerator/create-and-manage.md`.

## Как выбрать

- Генератор должен настраиваться из интерфейса — реализуйте `UserConfigurable` и `getSettingsFields()`.
- Достаточно подстановки без настроек — наследуйте `NumberGenerator` без `UserConfigurable`.

## Параметры

Класс-генератор наследуется от `NumberGenerator` и реализует методы:

- `getConfig` — возвращает текущие настройки, например формат времени.
- `setConfig` — устанавливает настройки при инициализации из базы.
- `getSettingsFields` — описывает поля настроек для интерфейса.
- `getTemplateWordsForParse` — перечисляет служебные слова, которые генератор обрабатывает.
- `getTemplateWordsSettings` — сопоставляет слова с названиями для кнопок интерфейса.
- `getAvailableForType` — возвращает типы нумераторов, с которыми работает генератор.
- `parseTemplate` — подставляет значение вместо служебного слова.
- `validateConfig` — проверяет корректность настроек.

## Пример

Регистрация в событии:

```php
RegisterModuleDependences(
    'main',
    'onNumberGeneratorsClassesCollect',
    'mymodule',
    'TimeNumberGenerator',
    'onGeneratorClassesCollect'
);
```

Класс генератора:

```php
<?php
use Bitrix\Main\Localization\Loc;
use Bitrix\Main\Numerator\Generator\NumberGenerator;
use Bitrix\Main\Numerator\Generator\Contract\UserConfigurable;
use Bitrix\Main\Numerator\Numerator;

class TimeNumberGenerator extends NumberGenerator implements UserConfigurable
{
    const TEMPLATE_WORD_TIME = "TIME";
    protected $format;

    /** @inheritdoc */
    public function getConfig()
    {
        return ['format' => $this->format];
    }

    /** @inheritdoc */
    public function setConfig($config)
    {
        $this->setFromArrayOrDefault('format', $config, 'H:i:s', 'string');
    }

    /** @inheritdoc */
    public static function getSettingsFields()
    {
        return [
            [
                'settingName' => 'format',
                'type'        => 'string',
                'default'     => 'H:i:s',
                'title'       => 'Формат времени',
            ],
        ];
    }

    /** @inheritdoc */
    public static function getTemplateWordsForParse()
    {
        return [static::getPatternFor(static::TEMPLATE_WORD_TIME)];
    }

    /** @inheritdoc */
    public static function getTemplateWordsSettings()
    {
        return [static::getTemplateFor(static::TEMPLATE_WORD_TIME) => 'time'];
    }

    /** @inheritdoc */
    public static function getAvailableForType()
    {
        return Numerator::NUMERATOR_DEFAULT_TYPE;
    }

    /** @inheritdoc */
    public function parseTemplate($template)
    {
        return str_replace(
            static::getPatternFor(static::TEMPLATE_WORD_TIME),
            date($this->format, time()),
            $template
        );
    }

    /** @inheritdoc */
    public function validateConfig($config)
    {
        $result = new \Bitrix\Main\Result();
        return $result;
    }
}
```

После подключения класса в интерфейсе отображается кнопка `time`. Клик по кнопке вставляет слово `{TIME}` в шаблон.

## Чек-лист

- [ ] Класс зарегистрирован в событии `onNumberGeneratorsClassesCollect`?
- [ ] Класс наследуется от `\Bitrix\Main\Numerator\Generator\NumberGenerator`?
- [ ] `parseTemplate()` подставляет значение вместо служебного слова?
- [ ] `getTemplateWordsForParse()` перечисляет все обрабатываемые слова?
- [ ] `getAvailableForType()` возвращает поддерживаемые типы нумераторов?
- [ ] Реализован `validateConfig()` с проверкой настроек?

## Связанные разделы

- @docs/advanced/numerator/overview.md — базовые и дополнительные генераторы.
- @docs/advanced/numerator/create-and-manage.md — создание нумератора.
