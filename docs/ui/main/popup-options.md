---
title: "Параметры Popup: размеры, контейнер и оформление"
description: "Параметры Popup из main.popup: width, height, resizable, targetContainer, disableScroll, closeIcon, overlay, angle, animation, padding и darkMode."
ai_summary: "Popup принимает размеры width/height и ограничения min/max, targetContainer для переноса контейнера окна, флаги закрытия closeIcon, autoHide, closeByEsc и cacheable. Оформление задают padding, borderRadius, background, className, darkMode, angle, overlay и animation."
tags: [bitrix, ui, popup, parameters, javascript]
---

# Параметры Popup: размеры, контейнер и оформление

## Описание

Конструктор `Popup` принимает объект с параметрами содержимого, положения, размеров и поведения окна. Передавайте только те значения, которые нужно изменить: остальные берутся по умолчанию.

По умолчанию `autoHide`, `closeByEsc`, `closeIcon`, `resizable`, `fixed` и `disableScroll` выключены. Окно остается кешируемым, если не изменить значение `cacheable`.

По умолчанию контейнер окна добавляется в `document.body`. Параметр `targetContainer` нужен, если окно должно находиться внутри конкретного DOM-элемента: например, внутри iframe или области со своей прокруткой.

## Границы

- Покрывает: параметры `Popup` — `width`, `height`, `resizable`, `targetContainer`, `disableScroll`, `closeIcon`, `overlay`, `angle`, `animation`, `padding`, `darkMode`.
- Не покрывает: создание окна, методы и события, выпадающее меню.
- Смежное — `@docs/ui/main/popup-create.md` — создание окна; `@docs/ui/main/popup-manage.md` — методы окна.

## Как выбрать

- Окно должно жить внутри своего DOM-элемента — задайте `targetContainer`.
- Нужно закрытие по клику вне окна или Esc — включите `autoHide` и `closeByEsc`.
- Нужно затемнение страницы — передайте `overlay` с `opacity`.

## Параметры

Размеры и контейнер:

- `width`, `height`, `minWidth`, `minHeight`, `maxWidth`, `maxHeight` — размеры окна в пикселях.
- `resizable` — изменение размера окна пользователем.
- `targetContainer` — DOM-элемент для контейнера окна; по умолчанию `document.body`.
- `disableScroll` — блокировка прокрутки контейнера на время показа.

Закрытие и поведение:

- `closeIcon` — кнопка закрытия в правой части окна.
- `closeIconSize` — размер кнопки: `CloseIconSize.SMALL` или `CloseIconSize.LARGE`.
- `closeByEsc` — закрытие по клавише `Esc`. По умолчанию `false`.
- `autoHide` — закрытие по клику вне окна. По умолчанию `false`.
- `autoHideHandler` — функция, которая проверяет клик перед автоматическим закрытием; верните `true`, чтобы разрешить закрытие.
- `cacheable` — сохранение окна после закрытия; `false` удаляет окно.
- `fixed` — фиксированное позиционирование.
- `draggable` — перетаскивание: `boolean` или объект с `element` и `restrict`.

Оформление и события:

- `padding` и `contentPadding` — отступы окна и области содержимого.
- `borderRadius` и `contentBorderRadius` — радиусы скругления.
- `background` и `contentBackground` — CSS-фон окна и содержимого.
- `contentColor` — цвет фона области содержимого: `white`, `gray` или любой CSS-цвет.
- `className` — дополнительный CSS-класс контейнера.
- `darkMode` — темный режим оформления.
- `titleBar` — заголовок окна: строка или объект с полем `content`.
- `angle` — стрелка к элементу привязки: `boolean` или объект с `offset` и `position` (`top`, `right`, `bottom`, `left`).
- `overlay` — затемнение страницы: `boolean` или объект с `backgroundColor`, `opacity` (0–100) и `blur`.
- `animation` — `fading`, `fading-slide`, `scale`, `false` или объект с `showClassName`, `closeClassName` и `closeAnimationType`.
- `events` — обработчики событий окна.

## Пример

```js
import { Popup } from 'main.popup';

const container = document.getElementById('popup-area');
const content = document.createElement('div');
content.textContent = 'Окно добавлено в выбранный контейнер.';

const popup = new Popup({
    id: 'container-popup',
    targetContainer: container,
    content,
    disableScroll: true,
});

popup.show();
```

Метод `setTargetContainer(container)` меняет контейнер уже созданного окна и переносит затемнение вместе с ним. Метод `getTargetContainer()` возвращает текущий контейнер.

## Антипаттерны

### ❌ `offsetTop` внутри `bindOptions`
```js
// ПЛОХО
new Popup({ bindElement: button, bindOptions: { offsetTop: 8 } });
```
**Почему плохо:** смещения задаются на верхнем уровне параметров, внутри `bindOptions` они игнорируются.
**Как надо:** передавать `offsetTop` и `offsetLeft` рядом с `bindElement`.

### ❌ `targetContainer` внутри iframe без учета документа
```js
// ПЛОХО
new Popup({ targetContainer: window.parent.document.body });
```
**Почему плохо:** прямое обращение к чужому документу ломается при кросс-доменном iframe.
**Как надо:** передавать элемент из того же документа, где создается окно.

## Чек-лист

- [ ] `offsetTop` и `offsetLeft` переданы на верхнем уровне, а не в `bindOptions`?
- [ ] `targetContainer` взят из документа, где создается окно?
- [ ] Для затемнения задан `overlay` с нужной `opacity`?
- [ ] `closeByEsc` и `autoHide` включены осознанно?
- [ ] `cacheable` не отключен без причины?

## Связанные разделы

- @docs/ui/main/popup-create.md — создание окна и привязка к элементу.
- @docs/ui/main/popup-manage.md — методы и события окна.
- @docs/ui/system/dialog.md — модальный диалог с готовым оформлением.
