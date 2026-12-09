---
title: "События ленты ui.timeline"
description: "Пространства имен и события ui.timeline: onAfterInit, onAfterRender, onScrollToTheBottom, onPinClick, onDeleteComplete, error, асинхронные события редактора."
ai_summary: "События ленты идут через EventEmitter. Пространства имен: BX.UI.Timeline.Stream, BX.UI.Timeline.Editor, BX.UI.Timeline.CommentEditor, BX.UI.Timeline.Comment, а у записи UI.Timeline.Item без префикса BX. События ленты и записи синхронные, события редактора и комментария бывают асинхронными и ждут промис."
tags: [bitrix, ui, timeline, javascript, events]
---

# События ленты ui.timeline

## Описание

Лента и ее части бросают события через `EventEmitter` из `main.core.events`. У событий ленты, редакторов и комментариев есть два способа подписки: метод `subscribe()` на объекте и глобальная подписка по полному имени события.

## Границы

- Покрывает: пространства имен `BX.UI.Timeline.*` и `UI.Timeline.Item`, события `onAfterInit`, `onAfterRender`, `onScrollToTheBottom`, `onPinClick`, `onDeleteComplete`, `error`.
- Не покрывает: типы записей, управление записями и подгрузку.
- Смежное — `@docs/ui/data/timeline.md`; редактор — `@docs/ui/data/timeline-comments.md`.

## Как выбрать

- Событие нужно для конкретной ленты — `stream.subscribe()`; экземпляр создает сама лента — глобальная подписка по полному имени.

## Параметры

| Класс | Пространство имен |
| --- | --- |
| `Stream` | `BX.UI.Timeline.Stream` |
| `Editor` и `CommentEditor` | `BX.UI.Timeline.Editor` и `BX.UI.Timeline.CommentEditor` |
| `Comment` | `BX.UI.Timeline.Comment` |
| `Item` | `UI.Timeline.Item` |

Пространство имен записи задано без префикса `BX`: для глобальной подписки используется `UI.Timeline.Item:onPinClick`.

| Событие | Когда срабатывает | Данные |
| --- | --- | --- |
| `Stream:onAfterInit` | В конце работы конструктора | `stream` — созданный объект ленты |
| `Stream:onAfterRender` | После отрисовки ленты | Нет |
| `Stream:onScrollToTheBottom` | При прокрутке до конца списка | Нет |
| `Stream:onPinClick` | При нажатии на скрепку | `item` — запись |
| `Item:onPinClick` | При нажатии на скрепку конкретной записи | Нет |
| `Item:onDeleteComplete` | После удаления записи | Нет |
| `Item:error` | При ошибке в записи | `message` — текст ошибки |

События редактора и комментария: `CommentEditor:onLoadVisualEditor` (асинхронное), `beforeSave` (синхронное), `onSave` (асинхронное), `afterSave`, `cancel`, `error`; `Comment:onLoadContent` (асинхронное), `onLoadFilesContent` (асинхронное), `onDelete` (асинхронное), `error`. Асинхронное событие ждет промис от обработчика и продолжает работу после разрешения.

На события конкретного объекта подписывайтесь методом `subscribe()`; глобальная подписка нужна для классов, экземпляры которых создает сама лента.

## Пример

```js
stream.subscribe('onAfterRender', () => {
    stream.getContainer().classList.add('document-timeline--ready');
});
```

```js
import { EventEmitter } from 'main.core.events';

EventEmitter.subscribe('BX.UI.Timeline.Comment:onDelete', (event) => {
    return deleteComment(event.getData().commentId);
});
```

```js
stream.subscribe('onPinClick', (event) => {
    const item = event.getData().item;

    BX.ajax.runAction('example.Timeline.updateIsFixed', {
        data: {
            id: item.getId(),
            isFixed: item.isFixed ? 'y' : 'n',
        },
    });
});
```

## Антипаттерны

### ❌ Глобальная подписка с префиксом BX для записи
```js
// ПЛОХО: событие не поймается
EventEmitter.subscribe('BX.UI.Timeline.Item:onPinClick', handler);
```
**Почему плохо:** пространство имен записи задано без префикса `BX`, поэтому полное имя — `UI.Timeline.Item:onPinClick`.
**Как надо:** подписываться на `UI.Timeline.Item:onPinClick` или использовать `stream.subscribe('onPinClick')`.

### ❌ Глобальная подписка вместо подписки на объект
```js
// ПЛОХО: обработчик поймает события всех лент страницы
EventEmitter.subscribe('BX.UI.Timeline.Stream:onAfterRender', handler);
```
**Почему плохо:** глобальная подписка получает события всех лент, и обработчик сработает не только для нужной.
**Как надо:** для конкретной ленты использовать `stream.subscribe('onAfterRender', handler)`.

### ❌ Синхронная обработка асинхронного события
```js
// ПЛОХО: данные не успеют загрузиться
EventEmitter.subscribe('BX.UI.Timeline.Comment:onLoadContent', (event) => {
    event.getData().comment.htmlDescription = html;
});
```
**Почему плохо:** асинхронное событие ждет промис; без его разрешения редактор или запись не узнает, что данные готовы.
**Как надо:** возвращать `Promise` из обработчика и разрешать его после загрузки данных.

## Чек-лист

- [ ] Для записи используется имя `UI.Timeline.Item:onPinClick`, без префикса `BX`?
- [ ] Для конкретной ленты применяется `stream.subscribe()`, а не глобальная подписка?
- [ ] Асинхронные события возвращают промис из обработчика?
- [ ] Имена событий соответствуют классу: `Stream`, `Editor`, `CommentEditor`, `Comment`?
- [ ] Подписка на `onAfterInit` оформлена до создания ленты?

## Связанные разделы

- @docs/ui/data/timeline.md — создание ленты.
- @docs/ui/data/timeline-comments.md — редактор комментариев.
- @docs/ui/data/timeline-server.md — серверная подготовка комментариев.
