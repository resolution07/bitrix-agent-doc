---
title: "Кнопки в PHP: Bitrix\\UI\\Buttons"
description: "PHP-классы кнопок Bitrix\\UI\\Buttons: рендер HTML, параметры air, counterStyle, target, JsCode и JsHandler, ButtonManager и Split-варианты."
ai_summary: "PHP-классы Bitrix\\UI\\Buttons формируют HTML кнопки и инициализацию через ButtonManager.createFromNode(). Button по умолчанию создает кнопку с Color::SUCCESS. Дополнительные параметры: air, counterStyle, target, click, className, classList, styles. Обработчики задают через JsCode или JsHandler. Split-варианты лежат в Bitrix\\UI\\Buttons\\Split."
tags: [bitrix, ui, buttons, php, javascript]
---

# Кнопки в PHP: Bitrix\UI\Buttons

## Описание

PHP-классы `Bitrix\UI\Buttons` нужны, когда кнопку формирует серверный код. Метод `render()` возвращает HTML и по умолчанию добавляет JavaScript-инициализацию через `ButtonManager.createFromNode()`.

Класс `Bitrix\UI\Buttons\Button` по умолчанию создает кнопку с цветом `Color::SUCCESS`. Передайте `color`, если нужен другой вариант оформления. Основные параметры совпадают с параметрами JavaScript-кнопки, PHP-классы дополнительно принимают настройки серверной разметки.

## Границы

- Покрывает: PHP-классы `Bitrix\UI\Buttons`, `render()`, параметры `air`, `counterStyle`, `target`, `JsCode`, `JsHandler`, `ButtonManager` и Split-варианты.
- Не покрывает: JavaScript-класс `Button`, Vue-компонент кнопки, места кнопок в панели инструментов.
- Смежное — `@docs/ui/controls/buttons-overview.md`, `@docs/ui/controls/buttons-split.md`.

## Как выбрать

- Нужен готовый JavaScript-код — `JsCode`; объявленная функция — `JsHandler`.
- Нужна разделенная кнопка — `Bitrix\UI\Buttons\Split\Button`.
- Нужен JS-объект уже отрисованной кнопки — `ButtonManager.createFromNode()` или `createByUniqId()`.

## Параметры

| Параметр | Описание |
| --- | --- |
| `air` | Включает Air Design, если определена константа `AIR_SITE_TEMPLATE`. По умолчанию `false` |
| `counterStyle` | Стиль счетчика из `Bitrix\UI\Counter\CounterStyle`. По умолчанию `null` |
| `target` | `target` для кнопки-ссылки: `_blank`, `_self`, `_parent` или `_top` |
| `click` | Альтернативное имя обработчика клика, принимает те же значения, что и `onclick` |
| `className` | CSS-классы из строки, разделенной пробелами |
| `classList` | CSS-классы из массива |
| `styles` | Встроенные стили из массива |

Для обработчиков используйте `JsCode`, если нужно передать готовый JavaScript-код, или `JsHandler`, если обработчик уже объявлен как JavaScript-функция.

В PHP доступны готовые классы `AddButton`, `ApplyButton`, `CancelButton`, `CloseButton`, `CreateButton`, `SaveButton`, `SendButton` и `SettingsButton`. Для всех перечисленных классов, кроме `SettingsButton`, есть разделенные варианты в пространстве имен `Bitrix\UI\Buttons\Split`.

## Пример

```php
use Bitrix\UI\Buttons\Button;
use Bitrix\UI\Buttons\Color;
use Bitrix\UI\Buttons\JsCode;
use Bitrix\UI\Buttons\Size;

\Bitrix\Main\UI\Extension::load('ui.buttons');

$button = new Button([
    'text' => 'Сохранить',
    'color' => Color::PRIMARY,
    'size' => Size::MEDIUM,
    'onclick' => new JsCode("console.log('Сохранение');"),
]);

$button->setUniqId('uibtn-example');

echo $button->render();
```

Если нужно получить JavaScript-объект кнопки, которую уже отрисовал PHP-класс, используйте `ButtonManager.createFromNode(node)` или `ButtonManager.createByUniqId(id)`.

```js
import { ButtonManager } from 'ui.buttons';

const button = ButtonManager.createByUniqId('uibtn-example');

if (button)
{
    button.setWaiting(true);
}
```

Кнопку можно настроить цепочкой методов.

```php
$button =
    (new Button())
        ->setText('Подождите')
        ->setColor(Color::LIGHT_BORDER)
        ->setWaiting()
;

echo $button->render();
```

Для разделенной кнопки используйте `Bitrix\UI\Buttons\Split\Button`.

```php
use Bitrix\UI\Buttons\JsCode;
use Bitrix\UI\Buttons\Split\Button as SplitButton;
use Bitrix\UI\Buttons\Split\Type;

$button = new SplitButton([
    'text' => 'Создать',
    'mainButton' => [
        'onclick' => new JsCode("console.log('Создать объект');"),
    ],
    'menuTarget' => Type::MENU,
    'menu' => [
        'items' => [
            [
                'id' => 'create-task',
                'text' => 'Создать задачу',
                'onclick' => new JsCode("console.log('Создать задачу');"),
            ],
        ],
    ],
]);

echo $button->render();
```

В PHP-классах для Air Design используется параметр `'air' => true` или метод `setAirDesign()`. Метод включает Air-оформление только если в окружении определена константа `AIR_SITE_TEMPLATE`.

## Антипаттерны

### ❌ Рендер кнопки без подключения расширения
```php
// ПЛОХО
echo (new Button(['text' => 'Сохранить']))->render();
```
**Почему плохо:** HTML отрисуется, но JavaScript-инициализация не найдет зависимости `ui.buttons`, и кнопка потеряет меню, состояния и счетчики.
**Как надо:** вызывать `\Bitrix\Main\UI\Extension::load('ui.buttons');` до рендера.

### ❌ Ожидание Air Design без AIR_SITE_TEMPLATE
```php
// ПЛОХО
$button = new Button(['text' => 'Сохранить', 'air' => true]);
```
**Почему плохо:** параметр `air` и `setAirDesign()` включают оформление только при определенной константе `AIR_SITE_TEMPLATE`; иначе кнопка останется в обычном виде.
**Как надо:** проверять наличие константы или использовать обычное оформление через `Color`.

### ❌ Строка вместо JsCode для обработчика
```php
// ПЛОХО
$button = new Button(['text' => 'Сохранить', 'onclick' => 'save();']);
```
**Почему плохо:** для серверного кода предусмотрены `JsCode` и `JsHandler`, которые контролируют вставку JavaScript и экранирование.
**Как надо:** передавать `new JsCode("save();")` или `new JsHandler('save')`.

## Чек-лист

- [ ] `Extension::load('ui.buttons')` вызван до `render()`?
- [ ] Обработчик передан объектом `JsCode` или `JsHandler`, а не строкой?
- [ ] Наличие `AIR_SITE_TEMPLATE` проверено перед `air => true`?
- [ ] У кнопки задан уникальный идентификатор через `setUniqId()`?
- [ ] Для разделенной кнопки использовано пространство имен `Split`?

## Связанные разделы

- @docs/ui/controls/buttons-overview.md — выбор API и создание кнопки.
- @docs/ui/controls/buttons-split.md — разделенная кнопка в JavaScript.
- @docs/framework/extensions/extension-usage.md — подключение расширений.
