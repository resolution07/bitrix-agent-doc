---
title: "Редактор комментариев ui.timeline"
description: "Редактор комментариев ui.timeline: CommentEditor, onLoadVisualEditor, beforeSave, onSave, afterSave, события комментария и серверные классы."
ai_summary: "CommentEditor — готовый редактор над лентой. Визуальный редактор приходит с сервера: onLoadVisualEditor ждет промис с html. onSave получает description, files, commentId и ждет comment с данными записи. Комментарий отрисовывает класс Comment, догружая текст и вложения через onLoadContent и onLoadFilesContent."
tags: [bitrix, ui, timeline, javascript, comments, editor]
---

# Редактор комментариев ui.timeline

## Описание

Редактор — блок над лентой, через который пользователь создает новые записи. Редакторы передают в параметре `editors` конструктора, и лента показывает их в самом верху. Класс `Editor` абстрактный: его `render()` бросает ошибку `This method should be overridden`, поэтому создавать экземпляр нельзя — наследуйте и переопределяйте отрисовку.

`CommentEditor` — готовый редактор комментариев и единственный наследник `Editor` в расширении. Он рисует поле ввода, подгружает визуальный редактор и бросает события на сохранении. Запросы к серверу он не отправляет.

## Параметры

Конструктор `CommentEditor` принимает `id` (пустое значение заменяется случайным) и `commentId` (только число; `0` — новый комментарий).

Асинхронные события ждут промис от обработчика:

- `onLoadVisualEditor` — при первом переходе в поле ввода; обработчик кладет готовую разметку в `html` данных события.
- `onSave` — при сохранении; данные содержат `description`, `files`, `commentId`; обработчик кладет данные новой записи в `comment`. После разрешения промиса редактор очищает поле, бросает `afterSave` и сворачивается; при отклонении читает `message` и бросает `error`.
- `beforeSave` — синхронное, до сохранения.

Новую запись в ленту редактор не добавляет — создайте ее в обработчике.

Запись комментария отрисовывает класс `Comment` (из объекта не экспортируется). Длинный текст и вложения догружаются событиями `onLoadContent`, `onLoadFilesContent` и `onDelete`. Кнопка развертывания появляется, если текст в `textDescription` длиннее 128 символов или есть файлы. Методы записи: `switchToEditMode()`, `switchToViewMode()`, `loadContent()`, `loadFilesContent()`, `getCommendEditor()` (имя с опечаткой в исходном коде).

## Пример

```js
import { Timeline } from 'ui.timeline';

const commentEditor = new Timeline.CommentEditor({
    id: 'DocumentCommentEditor',
});

const stream = new Timeline.Stream({
    items: documentHistory,
    editors: [
        commentEditor,
    ],
});
```

```js
import { EventEmitter } from 'main.core.events';

EventEmitter.subscribe('BX.UI.Timeline.CommentEditor:onLoadVisualEditor', (event) => {
    return new Promise((resolve, reject) => {
        BX.ajax.runAction('example.Comment.getVisualEditor', {
            data: {
                name: event.getData().name,
                commentId: event.getData().commentId,
            },
        }).then((response) => {
            event.getData().html = response.data.html;
            resolve();
        }).catch(reject);
    });
});
```

```js
EventEmitter.subscribe('BX.UI.Timeline.CommentEditor:onSave', (event) => {
    return new Promise((resolve, reject) => {
        BX.ajax.runAction('example.Comment.add', {
            data: {
                description: event.getData().description,
                files: event.getData().files,
            },
        }).then((response) => {
            event.getData().comment = response.data.comment;

            const item = stream.createItem(response.data.comment);
            if (item)
            {
                stream.insertItem(item);
            }

            resolve();
        }).catch((response) => {
            event.getData().message = response.errors[0].message;
            reject();
        });
    });
});
```

## Антипаттерны

### ❌ Создание экземпляра Editor
```js
// ПЛОХО: render() бросит ошибку
new Timeline.Editor({ id: 'editor' });
```
**Почему плохо:** `Editor` абстрактный, его `render()` бросает `This method should be overridden`.
**Как надо:** наследовать `Editor` и переопределять `render()` либо использовать готовый `CommentEditor`.

### ❌ Ожидание добавления записи редактором
```js
// ПЛОХО: комментарий сохранится, но в ленте не появится
EventEmitter.subscribe('onSave', () => saveComment());
```
**Почему плохо:** редактор не добавляет новую запись в ленту; это задача обработчика.
**Как надо:** в обработчике `onSave` создавать запись через `createItem()` и вставлять `insertItem()`.

### ❌ Строковый commentId
```js
// ПЛОХО: редактор пропустит строку
new Timeline.CommentEditor({ id: 'editor', commentId: '42' });
```
**Почему плохо:** `commentId` принимается только числом, строку редактор пропустит и будет считать комментарий новым.
**Как надо:** передавать число: `commentId: 42`.

## Связанные разделы

- @docs/ui/data/timeline.md — создание ленты.
- @docs/ui/data/timeline-events.md — события и пространства имен.
- @docs/ui/data/uploader.md — прием файлов для вложений.
