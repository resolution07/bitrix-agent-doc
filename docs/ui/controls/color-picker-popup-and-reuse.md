---
title: "Нижняя панель и настройки окна color_picker"
description: "Нижняя панель диалога color_picker: предпросмотр, ручной ввод кода, цвет по умолчанию, popupOptions и один диалог для нескольких полей."
ai_summary: "Панель под палитрой показывается, пока включен colorPreview или allowCustomColor либо задан defaultColor. popupOptions читается только в конструкторе: setOptions() и open() его пропускают. Один экземпляр обслуживает много элементов через open(options), пропущенные параметры сохраняют прежние значения."
tags: [bitrix, ui, color-picker, popup, javascript]
---

# Нижняя панель и настройки окна color_picker

## Описание

Под палитрой диалог выводит панель с квадратом предпросмотра, ссылкой «Указать код цвета» и ссылкой «По умолчанию». Состав панели зависит от трех параметров конструктора.

Квадрат предпросмотра закрашивается цветом образца под курсором и цветом, который вводят вручную. Показом управляет `colorPreview`.

Параметр `allowCustomColor` показывает ссылку «Указать код цвета». Поле ввода работает по правилам: символ `#` подставляется сам, принимается не больше шести символов (цифры и `A`–`F`), `Enter` применяет код, вставка из буфера срабатывает только для подходящего кода, а код с ошибкой подсвечивается и окно не закрывается.

Параметр `defaultColor` показывает ссылку «По умолчанию»: клик применяет заданный цвет через `onColorSelected`. Без параметра ссылка не рисуется.

## Параметры

- `popupOptions` (`PopupOptions`) — настройки окна `main.popup`; диалог объединяет их со своими значениями.
- `getPopupWindow()` — возвращает объект `Popup`; окно создается при первом обращении и переиспользуется.
- `open(options)` — принимает те же параметры, что конструктор, и применяет их перед показом.

Диалог задает окну четыре собственные настройки: `angle: true`, `autoHide: true`, `closeByEsc: true`, `noAllPaddings: true`. Обработчики событий окна передают в ключе `events` — например, `onPopupShow` и `onPopupClose`.

## Пример

```js
const field = document.getElementById('status-color');

const picker = new BX.ColorPicker({
    bindElement: field,
    onColorSelected: (color) => {
        field.dataset.color = color;
    },
    popupOptions: {
        offsetTop: 4,
        className: 'my-status-color-popup',
        events: {
            onPopupShow: () => {
                field.classList.add('is-picking');
            },
            onPopupClose: () => {
                field.classList.remove('is-picking');
            },
        },
    },
});
```

Один экземпляр для нескольких элементов страницы:

```js
const picker = new BX.ColorPicker({
    defaultColor: '#a1a6ac',
});

document.querySelectorAll('.status-color').forEach((field) => {
    field.addEventListener('click', () => {
        picker.open({
            bindElement: field,
            selectedColor: field.dataset.color || null,
            onColorSelected: (color) => {
                field.dataset.color = color;
                field.style.backgroundColor = color;
            },
        });
    });
});
```

## Антипаттерны

### ❌ Попытка скрыть панель только через `colorPreview: false`
```js
// ПЛОХО
new BX.ColorPicker({ colorPreview: false });
```
**Почему плохо:** `allowCustomColor` включен по умолчанию, поэтому панель остается.
**Как надо:** передать `colorPreview: false` и `allowCustomColor: false` и не задавать `defaultColor`.

### ❌ Изменение `popupOptions` у готового экземпляра
```js
// ПЛОХО
picker.setOptions({ popupOptions: { width: 400 } });
```
**Почему плохо:** диалог читает `popupOptions` только в конструкторе, а `setOptions()` и `open()` его пропускают.
**Как надо:** задавать настройки окна при создании экземпляра.

### ❌ Переиспользование диалога без сброса цвета
```js
// ПЛОХО
picker.open({ bindElement: field });
```
**Почему плохо:** пропущенный параметр сохраняет предыдущее значение, и в новом поле подсветится чужой цвет.
**Как надо:** сбрасывать значения явным `null`: `selectedColor: null`, `defaultColor: null`.

## Связанные разделы

- @docs/ui/controls/color-picker.md — подключение и открытие диалога.
- @docs/ui/controls/color-picker-palette.md — палитра и коды цвета.
- @docs/ui/main/popup-create.md — создание всплывающего окна.
- @docs/ui/main/popup-options.md — параметры `PopupOptions`.
