---
title: "Методы управления кнопкой"
description: "Методы Button из ui.buttons: render, renderTo, setText, setColor, setIcon, setState, setDisabled, setLink, атрибуты, dataset и эффект перелива."
ai_summary: "После создания экземпляра Button меняют методами: render() и renderTo(node) отрисовывают, setText/setColor/setSize/setIcon меняют оформление, setState/setDisabled/setWaiting управляют состоянием, setLink задает ссылку, setProps/setDataSet/addClass меняют атрибуты, startShimmer включает перелив."
tags: [bitrix, ui, buttons, methods, javascript]
---

# Методы управления кнопкой

## Описание

После создания экземпляра используйте методы `Button`, чтобы менять текст, оформление, состояние и обработчики. Сеттеры работают с уже выведенной кнопкой, повторный `render()` не нужен.

## Границы

- Покрывает: методы `Button` — `render()`, `renderTo()`, сеттеры текста, оформления, состояния, ссылки, атрибутов, `setDataSet()` и перелив.
- Не покрывает: параметры конструктора, значения состояний и счетчиков, меню кнопки.
- Смежное — `@docs/ui/controls/buttons-states.md`, `@docs/ui/controls/buttons-counters.md`.

## Как выбрать

- Кнопка уже выведена — меняйте ее сеттерами; `render()` нужен только для получения узла.
- Атрибуты `data-*` — через `setDataSet()`; прочие атрибуты — через `setProps()`.

## Параметры

Отрисовка:

| Метод | Что делает |
| --- | --- |
| `render()` | Возвращает DOM-элемент кнопки |
| `renderTo(node)` | Добавляет DOM-элемент кнопки в переданный контейнер и возвращает этот элемент |
| `getContainer()` | Возвращает DOM-элемент кнопки |

Текст, оформление и состояние:

| Метод | Что делает |
| --- | --- |
| `setText(text)` / `getText()` | Меняет и возвращает текст кнопки |
| `setColor(color)` / `getColor()` | Меняет и возвращает цвет из `ButtonColor` |
| `setSize(size)` / `getSize()` | Меняет и возвращает размер из `ButtonSize` |
| `setIcon(icon, iconPosition)` | Меняет иконку. `iconPosition` принимает `left` или `right` |
| `setCollapsedIcon(icon)` / `getIcon()` | Задает иконку свернутой кнопки и возвращает текущую иконку |
| `setState(state)` / `getState()` | Устанавливает состояние или очищает его при `null` |
| `setActive(flag)` / `isActive()` | Включает активное состояние и проверяет его |
| `setHovered(flag)` / `isHover()` | Включает состояние наведения и проверяет его |
| `setDisabled(flag)` / `isDisabled()` | Отключает и включает кнопку |
| `setWaiting(flag)` / `isWaiting()` | Включает ожидание и блокирует кнопку |
| `setClocking(flag)` / `isClocking()` | Включает индикатор времени и блокирует кнопку |
| `setNoCaps(flag)` / `isNoCaps()` | Управляет режимом без верхнего регистра |
| `setRound(flag)` / `isRound()` | Делает кнопку круглой |
| `setDropdown(flag)` / `isDropdown()` | Управляет признаком выпадающего меню |
| `setCollapsed(flag)` / `isCollapsed()` | Сворачивает кнопку до компактного вида |
| `setWide(flag)` / `isWide()` | Растягивает кнопку по ширине |
| `setDependOnTheme(flag)` | Включает оформление, зависящее от темы |

Ссылки и размеры: `setLink(link)` работает только для кнопки с тегом `ButtonTag.LINK`, `getLink()` возвращает адрес, `setMaxWidth(maxWidth)` и `getMaxWidth()` управляют максимальной шириной.

Счетчики и Air Design: `setCounter(counter)` и `getCounter()`, `setLeftCounter(options)` и `getLeftCounter()`, `setRightCounter(options)` и `getRightCounter()`, `setAirDesign(flag)` и `hasAirDesign()`, `setStyle(style)` и `getStyle()`, `setLeftCorners(flag)` и `setRightCorners(flag)`.

Атрибуты и дополнительные данные: `setProps(props)` и `getProps()`, `setDataSet(dataset)` и `getDataSet()`, `addClass(className)`, `removeClass(className)`, `getTag()`, `setId(id)` и `getId()`, `setContext(context)` и `getContext()`, `startShimmer()` и `stopShimmer()`.

## Пример

```js
import { Button, ButtonColor, ButtonState } from 'ui.buttons';

const button = new Button({
    text: 'Экспорт',
    color: ButtonColor.PRIMARY,
});

button.setWaiting(true);

BX.ajax.runAction('example.Export.start')
    .then(() => {
        button.setWaiting(false);
        button.setText('Файл готов');
        button.setState(ButtonState.ACTIVE);
    })
    .catch(() => {
        button.setWaiting(false);
    })
;
```

## Антипаттерны

### ❌ Повторный render() после изменения
```js
// ПЛОХО
button.setText('Готово');
container.append(button.render());
```
**Почему плохо:** сеттеры меняют уже выведенную кнопку, а повторная вставка `render()` создает дубль узла в контейнере.
**Как надо:** вызывать `setText()` и не вставлять кнопку повторно; `render()` нужен только для получения узла.

### ❌ setProps для data-атрибутов
```js
// ПЛОХО
button.setProps({ 'data-id': 42 });
```
**Почему плохо:** для `data-*` предназначен `setDataSet()`, а `getProps()` возвращает атрибуты без `class`, `type` и `data-*` — данные будет сложно прочитать обратно.
**Как надо:** `button.setDataSet({ id: 42 })` — ключ передается без префикса `data-`.

## Чек-лист

- [ ] После `setText()` и других сеттеров не вызывается повторный `render()`?
- [ ] Для `data-*` используется `setDataSet()` без префикса `data-`?
- [ ] `setLink()` вызывается только у кнопки с тегом `LINK`?
- [ ] Состояние ожидания снимается и при ошибке запроса?
- [ ] Для счетчиков Air-кнопки используются `setLeftCounter()` и `setRightCounter()`?

## Связанные разделы

- @docs/ui/controls/buttons-states.md — состояния кнопки.
- @docs/ui/controls/buttons-counters.md — счетчики и их методы.
- @docs/ui/controls/buttons-menu.md — меню и события кнопки.
