---
title: "Серверная часть комментариев ui.timeline"
description: "Классы Bitrix\\UI\\Timeline\\Comment и CommentParser: ответы редактора, сохранение вложений, упоминания, разбор BB-кодов в HTML и текст."
ai_summary: "Bitrix\\UI\\Timeline\\Comment собирает ответы для редактора: getVisualEditorResponse, getFilesContentResponse, saveFiles, getFileUserFields, sendMentions. CommentParser разбирает BB-коды: getHtml, getText, getMentionedUserIds, setUserFields. Разбор зависит от модулей blog, forum, socialnetwork; упоминания работают с im, вложения — с disk."
tags: [bitrix, ui, timeline, php, comments, bbcode]
---

# Серверная часть комментариев ui.timeline

## Описание

Серверную часть комментариев обслуживают два класса пространства имен `Bitrix\UI\Timeline`. Через них отвечают на асинхронные события редактора: собирают HTML визуального редактора, разбирают текст и рассылают уведомления об упоминаниях.

Класс `Comment` строит ответы для интерфейса. Конструктор принимает идентификатор объекта пользовательских полей и имя поля для вложений — через них класс находит файлы, приложенные к комментарию.

## Границы

- Покрывает: `Bitrix\UI\Timeline\Comment` (`getVisualEditorResponse`, `getFilesContentResponse`, `saveFiles`, `sendMentions`) и `CommentParser` (`getHtml`, `getText`, `getMentionedUserIds`).
- Не покрывает: JavaScript-редактор и ленту, коды ошибок загрузки файлов.
- Смежное — `@docs/ui/data/timeline.md`; редактор — `@docs/ui/data/timeline-comments.md`.

## Как выбрать

- Нужен HTML для `htmlDescription` — `getHtml()`; нужен текст для поиска и `textDescription` — `getText()`.
- Нужны уведомления об упоминаниях — `sendMentions()` при установленном `im`; без модуля функцию отключают.

## Параметры

`Bitrix\UI\Timeline\Comment`:

- `getVisualEditorResponse($name, $id, $text)` — собирает компонент `bitrix:main.post.form` с настроенным набором кнопок; результат возвращают из действия, которое вызывает обработчик `onLoadVisualEditor`;
- `getFilesContentResponse($id)` — собирает компонент показа вложений или `null`, если файлов нет;
- `saveFiles($id, $files)` — сохраняет вложения в пользовательское поле объекта;
- `getFileUserFields($id)` — возвращает пользовательские поля с файлами; без модуля `disk` — пустой массив;
- `sendMentions($id, $fromUserId, $text, $message, $previouslyMentionedUserIds, $options)` — отправляет уведомления упомянутым пользователям и возвращает идентификаторы сообщений.

`CommentParser` разбирает текст из визуального редактора в формате BB-кодов:

- `getHtml($text)` — преобразует BB-коды в HTML и раскодирует эмодзи; подходит для `htmlDescription`;
- `getText($text)` — убирает разметку; подходит для `textDescription` и поиска;
- `getMentionedUserIds($text)` — возвращает идентификаторы упомянутых пользователей;
- `setUserFields($userFields)` — задает пользовательские поля для разбора и возвращает объект.

## Пример

```php
use Bitrix\UI\Timeline\CommentParser;

$parser = new CommentParser();

$comment = [
    'id' => $commentId,
    'action' => 'comment',
    'htmlDescription' => $parser->getHtml($text),
    'textDescription' => $parser->getText($text),
    'createdTimestamp' => $createdTime->getTimestamp() * 1000,
    'userId' => $userId,
];
```

## Антипаттерны

### ❌ Расчет на полный разбор без blog/forum/socialnetwork
```php
// ПЛОХО: часть BB-кодов останется необработанной
$html = (new CommentParser())->getHtml($text);
```
**Почему плохо:** разбор опирается на модули `blog`, `forum` и `socialnetwork`: класс берет первый установленный, а без них использует базовый разборщик.
**Как надо:** проверять установленные модули или тестировать разметку на целевой установке.

### ❌ Уведомления без модуля im
```php
// ПЛОХО: упоминания не уйдут
$comment->sendMentions($id, $userId, $text, $message);
```
**Почему плохо:** уведомления об упоминаниях уходят только с установленным модулем `im`, а вложения работают только с `disk`.
**Как надо:** проверять наличие модулей до вызова или отключать функцию.

### ❌ Секунды в createdTimestamp
```php
// ПЛОХО: запись попадет в 1970 год
'createdTimestamp' => $createdTime->getTimestamp(),
```
**Почему плохо:** лента ожидает миллисекунды, поэтому запись с секундами попадет в 1970 год.
**Как надо:** умножать на `1000`: `$createdTime->getTimestamp() * 1000`.

## Чек-лист

- [ ] `createdTimestamp` собирается умножением секунд на `1000`?
- [ ] Модули `blog`, `forum`, `socialnetwork` учтены при разборе BB-кодов?
- [ ] Вызов `sendMentions()` защищен проверкой модуля `im`?
- [ ] `saveFiles()` не вызывается без модуля `disk`, если вложения не нужны?
- [ ] Для `htmlDescription` используется `getHtml()`, для текста — `getText()`?

## Связанные разделы

- @docs/ui/data/timeline.md — создание ленты.
- @docs/ui/data/timeline-comments.md — редактор комментариев.
- @docs/ui/data/timeline-events.md — события ленты.
