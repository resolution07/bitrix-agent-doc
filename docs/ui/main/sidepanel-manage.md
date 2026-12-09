---
title: "Управление слайдерами main.sidepanel"
description: "Стек открытых панелей main.sidepanel: getTopSlider, getSlider, close, closeAll, destroy, minimize, полноэкранный режим и обмен сообщениями между слайдерами."
ai_summary: "BX.SidePanel.Instance хранит стек слайдеров: getTopSlider() и getSlider(url) возвращают панель, close() закрывает верхнюю, а конкретную закрывают методом самого слайдера. postMessage, postMessageAll и postMessageTop передают сообщения между панелями и страницей."
tags: [bitrix, ui, sidepanel, javascript, events]
---

# Управление слайдерами main.sidepanel

## Описание

`BX.SidePanel.Instance` хранит стек открытых слайдеров. Верхний слайдер считается текущим. Через менеджер получают открытые панели, закрывают их, перезагружают и передают сообщения между панелями и основной страницей.

Метод `close()` работает с верхним слайдером. Если нужно закрыть конкретный слайдер, получите его через `getSlider(url)` и вызовите `close()` у самого слайдера.

Менеджер передает сообщения между слайдерами и основной страницей. Источником может быть URL слайдера, объект `Window` или экземпляр `Slider`. Используйте сообщения, когда содержимое внутри панели должно уведомить внешнюю страницу или соседние слайдеры об изменении данных.

## Границы

- Покрывает: стек слайдеров `BX.SidePanel.Instance` — `getTopSlider`, `getSlider`, `close`, `closeAll`, `destroy`, `hide`, `unhide`, полноэкранный режим и сообщения.
- Не покрывает: открытие панели и параметры слайдера.
- Смежное — `@docs/ui/main/sidepanel-open.md`; `@docs/ui/main/sidepanel-options.md`.

## Как выбрать

- Нужно закрыть конкретную панель — получите ее через `getSlider(url)`.
- Панель понадобится снова — используйте `hide()` и `unhide()`, а не `destroy()`.
- Нужно уведомить основную страницу — вызывайте `postMessageTop()`.

## Параметры

Методы менеджера:

- `open(url, options)` — открывает слайдер.
- `maximize(url, options)` — открывает слайдер из свернутого состояния.
- `close(immediately, callback)` — закрывает верхний слайдер.
- `closeAll(immediately)` — закрывает все слайдеры сверху вниз.
- `minimize(immediately, callback)` — сворачивает верхний слайдер.
- `reload()` — перезагружает верхний слайдер.
- `destroy(url)` — уничтожает слайдер по URL.
- `getTopSlider()` — верхний слайдер или `null`.
- `getSlider(url)` — открытый слайдер по URL или `null`.
- `getOpenSliders()`, `getOpenSlidersCount()` — открытые панели и их количество.
- `hide()` и `unhide()` — скрывают и возвращают панели без уничтожения.
- `enterFullScreen()`, `exitFullScreen()` — полноэкранный режим.

Методы сообщений принимают источник, идентификатор события и данные:

- `postMessage(source, eventId, data)` — в предыдущий слайдер, иначе на основную страницу.
- `postMessageAll(source, eventId, data)` — во все слайдеры, кроме источника, и на страницу.
- `postMessageTop(source, eventId, data)` — на основную страницу.

## Пример

```js
const slider = BX.SidePanel.Instance.getTopSlider();

if (slider)
{
    slider.reload();
}
```

Закрытие конкретной панели:

```js
const slider = BX.SidePanel.Instance.getSlider('/crm/deal/details/15/');

if (slider)
{
    slider.close();
}
```

Сообщение на основную страницу:

```js
const slider = BX.SidePanel.Instance.getTopSlider();

if (slider)
{
    BX.SidePanel.Instance.postMessageTop(slider, 'deal-updated', {
        id: 15,
    });
}
```

## Антипаттерны

### ❌ `close()` вместо закрытия нужной панели
```js
// ПЛОХО
BX.SidePanel.Instance.close();
```
**Почему плохо:** метод закрывает верхний слайдер, а не тот, который изменил данные; при вложенных панелях закроется не та.
**Как надо:** получать панель через `getSlider(url)` и вызывать `close()` у нее.

### ❌ `destroy(url)` для скрытия панели
```js
// ПЛОХО
BX.SidePanel.Instance.destroy('/tasks/1/');
```
**Почему плохо:** панель уничтожается вместе с состоянием и кешем; вернуть ее без повторной загрузки нельзя.
**Как надо:** использовать `hide()` и `unhide()`, если панель понадобится снова.

### ❌ Передача сообщения без идентификатора события
```js
// ПЛОХО
BX.SidePanel.Instance.postMessageTop(slider, {}, { id: 15 });
```
**Почему плохо:** получатель не сможет отличить сообщение от других, подписки не сработают.
**Как надо:** задавать стабильное имя события, например `deal-updated`.

## Чек-лист

- [ ] Конкретная панель закрывается через `getSlider(url)`, а не `close()`?
- [ ] `destroy(url)` не используется для временного скрытия?
- [ ] Сообщение передается со стабильным идентификатором события?
- [ ] Проверяется `null` от `getTopSlider()` и `getSlider()`?
- [ ] `reload()` вызывается у нужного слайдера, а не у верхнего по умолчанию?

## Связанные разделы

- @docs/ui/main/sidepanel-open.md — открытие панели.
- @docs/ui/main/sidepanel-options.md — параметры слайдера.
- @docs/ui/main/sidepanel-events-and-anchors.md — события и автопривязка.
