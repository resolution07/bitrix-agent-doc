---
title: "Ссылка, статус и иконка метки ui.label"
description: "Метка-ссылка, индикаторы status loading и check, иконка-крестик, customClass и сеттеры Label: setText, setColor, setStatus, getContainer."
ai_summary: "Параметр link делает метку тегом a, status показывает loading или check, icon подписывает крестик на DOM-события. Сеттеры setText, setColor, setSize, setFill и setStatus меняют готовую метку; setLink и setCustomClass только записывают значение. Корневой узел возвращают render() и getContainer(), удалять метку нужно самостоятельно."
tags: [bitrix, ui, label, javascript, event, css]
---

# Ссылка, статус и иконка метки ui.label

## Описание

Параметры `link`, `status`, `icon` и `customClass` добавляют метке поведение: переход по адресу, индикатор операции, кнопку закрытия и собственное оформление. Сеттеры класса `Label` меняют уже выведенную на страницу метку, поэтому вызывать `render()` заново не нужно.

## Границы

- Покрывает: параметры `link`, `status` со значениями `loading` и `check`, `icon` с обработчиками, `customClass` и сеттеры `Label` — `setText`, `setColor`, `setStatus`.
- Не покрывает: создание метки, константы `LabelColor` и `LabelSize`, системную метку.
- Смежное — `@docs/ui/system/ui-label.md`; цвета и размеры — `@docs/ui/system/ui-label-colors-sizes.md`.

## Как выбрать

- Если нужен индикатор операции — `status: 'loading'`, по завершении `setStatus('check')`.
- Если метка должна быть ссылкой — `link` в конструкторе.
- Если нужна кнопка закрытия — `icon` с обработчиком `click`.

## Параметры

- `link` — адрес ссылки: класс отрисовывает метку тегом `a`, при наведении появляется пунктирное подчеркивание.
- `status` — индикатор слева от текста: `loading` (вращающийся индикатор) или `check` (галочка из набора `ui.icon-set`). Регистр значения роли не играет.
- `icon` — объект с обработчиками событий для иконки-крестика: ключи — имена событий, значения — функции.
- `customClass` — произвольный CSS-класс в общем списке рядом с классами цвета, размера и заливки.

Сеттеры и геттеры: `setText()`, `getText()`, `setColor()`, `getColor()`, `setSize()`, `getSize()`, `setFill()`, `getFill()`, `setStatus()`, `setLink()`, `getLink()`, `setCustomClass()`, `getCustomClass()`, `getClassList()`. Корневой узел возвращают `render()` (применяет индикатор статуса) и `getContainer()` (не применяет индикатор).

## Пример

```js
import { Label, LabelColor, LabelSize } from 'ui.label';

const label = new Label({
    text: 'Проводится',
    color: LabelColor.LIGHT_BLUE,
    size: LabelSize.LG,
    fill: true,
    status: 'loading',
});

document.getElementById('document-status').append(label.render());

conductDocument().then(() => {
    label.setText('Проведен');
    label.setColor(LabelColor.SUCCESS);
    label.setStatus('check');
});
```

Метка-ссылка и иконка действия:

```js
import { Label, LabelColor, LabelSize } from 'ui.label';

const label = new Label({
    text: 'Акт № 12',
    color: LabelColor.PRIMARY,
    size: LabelSize.SM,
    link: '/company/documents/detail/12/',
});
```

```js
const filterLabel = new Label({
    text: 'Тип документа: акт',
    color: LabelColor.LIGHT_BLUE,
    size: LabelSize.SM,
    fill: true,
    icon: {
        click: () => {
            filterLabel.getContainer().remove();
        },
    },
});

document.getElementById('document-filters').append(filterLabel.render());
```

## Антипаттерны

### ❌ setLink() у готовой метки
```js
// ПЛОХО
label.setLink('/company/documents/detail/12/');
```
**Почему плохо:** класс выбирает тег один раз при сборке разметки; `setLink()` меняет только значение свойства, а тег и адрес в разметке остаются прежними.
**Как надо:** передавать адрес в конструктор через `link`.

### ❌ setCustomClass() без повторного применения стилей
```js
// ПЛОХО
label.setCustomClass('document-status-overdue');
```
**Почему плохо:** метод записывает класс в объект, но строку классов в разметке не пересобирает — класс появится только после ближайшего `setColor()`, `setSize()` или `setFill()`.
**Как надо:** передавать класс в конструктор через `customClass`.

### ❌ Свой класс без ui-label для фона
```css
/* ПЛОХО */
.document-status-overdue {
    background-color: var(--ui-color-palette-orange-50);
}
```
**Почему плохо:** расширение задает заливку правилом из двух классов, поэтому одного своего класса для переопределения фона не хватит.
**Как надо:** перечислять свой класс вместе с `ui-label`: `.ui-label.document-status-overdue { ... }`.

## Чек-лист

- [ ] Передается ли `link` в конструктор, а не через `setLink()`?
- [ ] Передается ли `customClass` в конструктор, а не через `setCustomClass()`?
- [ ] Перечислен ли свой класс вместе с `ui-label` в CSS?
- [ ] Удаляется ли метка вручную в обработчике `icon.click`?
- [ ] Учтено ли, что `getContainer()` не применяет индикатор статуса?

## Связанные разделы

- @docs/ui/system/ui-label.md — создание метки.
- @docs/ui/system/ui-label-colors-sizes.md — цвета и размеры.
- @docs/ui/system/label.md — системная метка.
