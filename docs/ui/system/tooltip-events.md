---
title: "Отключение карточки и события ui.tooltip"
description: "Класс BX.UI.Tooltip: disable, enable, getDisabledStatus, getLoader, getIdPrefix и глобальные события onTooltipShow, onTooltipInsertData, onTooltipHide."
ai_summary: "Tooltip.disable() запрещает показ новых карточек, enable() разрешает, getDisabledStatus() сообщает статус, getLoader() возвращает адрес стандартного обработчика. События onTooltipShow, onTooltipInsertData и onTooltipHide дают объект TooltipBalloon через getCompatData(). onTooltipHide приходит три раза на одно закрытие."
tags: [bitrix, ui, tooltip, events, javascript]
---

# Отключение карточки и события ui.tooltip

## Описание

Класс `BX.UI.Tooltip` управляет показом карточек на всей странице. Запрет нужен на время операций, которым карточка мешает: перетаскивания элемента, выделения мышью, показа собственного всплывающего окна над тем же элементом.

## Границы

- Покрывает: `BX.UI.Tooltip` — `disable()`, `enable()`, `getDisabledStatus()`, `getLoader()`, `getIdPrefix()` и события `onTooltipShow`, `onTooltipInsertData`, `onTooltipHide`.
- Не покрывает: разметку карточки, состав данных, свой обработчик.
- Смежное — `@docs/ui/system/tooltip.md`; состав карточки — `@docs/ui/system/tooltip-content.md`.

## Как выбрать

- Если нужны данные карточки — подписка на `onTooltipInsertData`.
- Если нужен только факт появления карточки — `onTooltipShow`.
- Если карточка мешает операции — `disable()` с парным `enable()`.

## Параметры

| Метод | Описание |
| --- | --- |
| `disable()` | Запрещает показ карточек. Уже открытая карточка остается на экране, новые не появляются |
| `enable()` | Снова разрешает показ карточек |
| `getDisabledStatus()` | Возвращает `true`, если показ карточек запрещен |
| `getLoader()` | Возвращает адрес стандартного обработчика данных |
| `getIdPrefix()` | Возвращает приставку идентификаторов карточки |

Расширение отправляет три глобальных события. В совместимых данных приходит объект карточки — экземпляр класса `TooltipBalloon`; получить его можно методом `getCompatData()`.

| Событие | Когда срабатывает |
| --- | --- |
| `onTooltipShow` | При показе карточки, после вставки заготовки разметки на страницу |
| `onTooltipInsertData` | При вставке в карточку данных, которые вернул компонент или свой обработчик |
| `onTooltipHide` | При скрытии карточки |

Событие `onTooltipShow` приходит раньше ответа с данными, а `onTooltipInsertData` — после него. Если обработчику нужны имя, должность или поля карточки, подписывайтесь на оба события: при повторном наведении разметка уже готова и данные заново не запрашиваются.

Событие `onTooltipHide` расширение отправляет на каждом шаге затухания карточки — три раза подряд на одно закрытие.

## Пример

```js
import { Event } from 'main.core';
import { Tooltip } from 'ui.tooltip';

const list = document.getElementById('employee-list');

Event.bind(list, 'dragstart', () => {
    Tooltip.disable();
});

Event.bind(list, 'dragend', () => {
    Tooltip.enable();
});
```

```js
import { EventEmitter } from 'main.core.events';
import { Dom, Tag } from 'main.core';

EventEmitter.subscribe('onTooltipInsertData', (event) => {
    const [ tooltip ] = event.getCompatData();

    Dom.append(
        Tag.render`<div class="storage-tooltip-note">Доступ к складу открыт</div>`,
        tooltip.DIV,
    );
});

EventEmitter.subscribe('onTooltipHide', (event) => {
    const [ tooltip ] = event.getCompatData();

    Dom.removeClass(tooltip.node, 'storage-user-selected');
});
```

Свойство `DIV` объекта карточки — контейнер с ее содержимым, свойство `node` — элемент страницы, на который навели курсор.

## Антипаттерны

### ❌ Неидемпотентный обработчик onTooltipHide
```js
// ПЛОХО
EventEmitter.subscribe('onTooltipHide', (event) => {
    const [ tooltip ] = event.getCompatData();
    tooltip.node.remove(); // элемент страницы удален
});
```
**Почему плохо:** `onTooltipHide` приходит на каждом шаге затухания — три раза на одно закрытие; обработчик, который удаляет или переключает элемент, сработает повторно и сломает страницу.
**Как надо:** писать обработчик так, чтобы повторный вызов ничего не ломал, например снимать класс через `Dom.removeClass()`.

### ❌ Чтение данных в onTooltipShow
```js
// ПЛОХО
EventEmitter.subscribe('onTooltipShow', (event) => {
    const [ tooltip ] = event.getCompatData();
    console.log(tooltip.DIV.textContent); // данных еще нет
});
```
**Почему плохо:** `onTooltipShow` приходит раньше ответа с данными, поэтому имени, должности и полей в карточке еще нет.
**Как надо:** читать данные в `onTooltipInsertData` или подписываться на оба события.

### ❌ Запрет карточек без парного enable()
```js
// ПЛОХО
Tooltip.disable();
// ... операция завершилась, карточки так и не вернулись
```
**Почему плохо:** после `disable()` карточки не появляются на всей странице до перезагрузки или вызова `enable()`.
**Как надо:** включать показ обратно в обработчике завершения операции (`dragend`, `mouseup` и т.п.).

## Чек-лист

- [ ] Идемпотентен ли обработчик `onTooltipHide`?
- [ ] Читаются ли поля карточки в `onTooltipInsertData`, а не в `onTooltipShow`?
- [ ] Вызывается ли `enable()` после каждого `disable()`?
- [ ] Используется ли `getCompatData()` для получения объекта карточки?
- [ ] Учтено ли, что `onTooltipHide` приходит трижды на одно закрытие?

## Связанные разделы

- @docs/ui/system/tooltip.md — подключение и атрибуты карточки.
- @docs/ui/system/tooltip-content.md — состав карточки.
- @docs/ui/system/tooltip-loader.md — свой обработчик данных.
