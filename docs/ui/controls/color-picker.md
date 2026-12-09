---
title: "Диалог выбора цвета color_picker: подключение и открытие"
description: "Диалог выбора цвета color_picker: загрузка расширения, класс BX.ColorPicker, открытие окна рядом с элементом, параметры конструктора и методы open/close."
ai_summary: "color_picker объявляет глобальный класс BX.ColorPicker и показывает палитру во всплывающем окне main.popup. Экземпляр создают с bindElement и onColorSelected, окно открывают методом open(). Все параметры конструктора необязательны, метода destroy() нет."
tags: [bitrix, ui, color-picker, javascript, main.popup]
---

# Диалог выбора цвета color_picker: подключение и открытие

## Описание

Диалог выбора цвета — всплывающее окно с палитрой. Пользователь кликает по образцу цвета, диалог закрывается, а код получает выбранный цвет строкой в формате HEX.

Диалог подходит для сценариев, где цвет выбирают из готового набора: цвет метки, статуса или элемента оформления. Диалог не поле формы: разработчик сам рисует элемент, к которому привязано окно, и сам сохраняет выбранный цвет.

В Bitrix Framework за выбор цвета отвечает расширение `color_picker` модуля main. Оно объявляет класс `BX.ColorPicker` и показывает палитру во всплывающем окне расширения `main.popup`. Расширение загружает зависимости само: `main.popup`, дизайн-токены `ui.design-tokens` и собственные стили.

## Границы

- Покрывает: расширение `color_picker`, класс `BX.ColorPicker`, параметры конструктора, методы `open()`, `close()` и `setOptions()`.
- Не покрывает: палитру и форматы кода цвета, нижнюю панель, параметры `PopupOptions`.
- Смежное — `@docs/ui/controls/color-picker-palette.md`, `@docs/ui/controls/color-picker-popup-and-reuse.md`.

## Параметры

- `bindElement` (`Element`) — элемент, рядом с которым открывается окно. По умолчанию привязки нет.
- `selectedColor` (`string`) — цвет, подсвеченный в палитре при открытии.
- `defaultColor` (`string`) — цвет для ссылки «По умолчанию».
- `allowCustomColor` (`boolean`) — ссылка «Указать код цвета». По умолчанию `true`.
- `colorPreview` (`boolean`) — квадрат предпросмотра. По умолчанию `true`.
- `colors` (`Array[]`) — своя палитра рядами образцов. По умолчанию семь рядов.
- `onColorSelected` (`function`) — обработчик выбора цвета.
- `popupOptions` (`PopupOptions`) — настройки всплывающего окна.

Метод `setOptions(options)` принимает тот же набор параметров и меняет их у готового экземпляра: диалог вызывает его сам при каждом `open()`. Метод `open()` собирает содержимое заново и показывает окно рядом с элементом привязки. Метод `close()` закрывает окно.

## Пример

```js
const box = document.getElementById('status-color');

const picker = new BX.ColorPicker({
    bindElement: box,
    selectedColor: '#00bbb4',
    onColorSelected: (color) => {
        box.style.backgroundColor = color;
    },
});

box.addEventListener('click', () => {
    picker.open();
});
```

Подключение расширения из PHP:

```php
\Bitrix\Main\UI\Extension::load('color_picker');
```

## Антипаттерны

### ❌ Импорт класса как ES-модуля
```js
// ПЛОХО
import { ColorPicker } from 'color_picker';
```
**Почему плохо:** расширение входит в ядро и не собрано как модуль JavaScript, поэтому такой импорт не работает — класс доступен только глобально.
**Как надо:** использовать `new BX.ColorPicker({...})`, а расширение загружать через `\Bitrix\Main\UI\Extension::load('color_picker')` или `rel` в `config.php`.

### ❌ Попытка вызвать `destroy()`
```js
// ПЛОХО
picker.destroy();
```
**Почему плохо:** метода `destroy()` у класса нет, вызов завершится ошибкой.
**Как надо:** очистить ссылку на экземпляр `BX.ColorPicker`, когда диалог больше не нужен.

## Чек-лист

- [ ] Класс используется глобально как `BX.ColorPicker`, без ES-импорта?
- [ ] Расширение загружено через `Extension::load('color_picker')` или `rel`?
- [ ] Метод `destroy()` не вызывается?
- [ ] Код цвета сохраняется в обработчике `onColorSelected`?
- [ ] Элемент привязки передан в `bindElement` или `open()`?

## Связанные разделы

- @docs/ui/controls/color-picker-palette.md — палитра и коды цвета.
- @docs/ui/controls/color-picker-popup-and-reuse.md — настройки окна и один диалог для нескольких элементов.
- @docs/ui/main/popup-create.md — всплывающее окно, на котором построен диалог.
- @docs/ui/system/chip.md — компактный элемент для показа выбранного цвета.
