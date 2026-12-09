---
title: "Лента событий ui.timeline"
description: "Расширение ui.timeline: класс Stream, подключение, параметры items, users, pageSize, tasks, editors и поля записи id, action, title, description."
ai_summary: "Timeline.Stream отрисовывает историю объекта записями, сгруппированными по дням. Конструктор принимает items, users, nameFormat, pageSize, tasks, editors, itemClasses. Запись описывают поля id, action, title, description, createdTimestamp, userId, isFixed, data. render() возвращает узел и переиспользует уже созданные."
tags: [bitrix, ui, timeline, javascript, history]
---

# Лента событий ui.timeline

## Описание

Лента событий показывает историю объекта: кто и когда изменил стадию, какие поля заполнил, какие комментарии оставил. Записи лента выводит в том порядке, в каком они переданы, и группирует по дням.

Ленту применяют на странице отдельного объекта — заявки, документа, задания, — когда нужна хронология изменений и обсуждение рядом с ней. Расширение только отрисовывает данные и сообщает о действиях пользователя событиями. Запросы к серверу оно не отправляет.

В Bitrix Framework за ленту отвечает расширение `ui.timeline`. Оно экспортирует `Timeline` с классами `Stream`, `Item`, `History`, `StageChange`, `FieldsChange`, `Editor` и `CommentEditor`.

## Границы

- Покрывает: расширение `ui.timeline`, `Timeline.Stream`, параметры `items`, `users`, `nameFormat`, `pageSize`, `tasks`, `editors`, `itemClasses`, поля записи и `render()`.
- Не покрывает: классы отрисовки записей, управление записями, редактор комментариев.
- Смежное — `@docs/ui/data/timeline-items.md`; редактор — `@docs/ui/data/timeline-comments.md`.

## Параметры

```php
\Bitrix\Main\UI\Extension::load('ui.timeline');
```

```js
import { Timeline } from 'ui.timeline';
```

Классы лежат внутри объекта: `Timeline.Stream`, `Timeline.Item` и остальные. Вне модульного JavaScript объект доступен как `BX.UI.Timeline`.

| Параметр `Stream` | Тип | Описание |
| --- | --- | --- |
| `items` | `Array` | Записи общего списка. По умолчанию пустой массив |
| `users` | `Object` | Авторы: ключ — идентификатор, значение — объект с `fullName`, `link`, `photo` |
| `nameFormat` | `string` | Формат имени пользователя, передается каждой записи |
| `pageSize` | `number` | Число записей на страницу; ноль и отрицательное заменяются на `20` |
| `tasks` | `Array` | Записи раздела запланированных заданий |
| `editors` | `Editor[]` | Редакторы над лентой; другие объекты пропускаются |
| `itemClasses` | `Array` | Свои типы записей парами «код типа — класс» |

| Поле записи | Тип | Описание |
| --- | --- | --- |
| `id` | `number` \| `string` | Идентификатор для `getItem()` и `getTask()` |
| `action` | `string` | Код типа записи, по нему выбирается класс отрисовки |
| `itemClassName` | `string` | Имя класса отрисовки вместо класса из `action` |
| `title` | `string` | Заголовок, экранируется |
| `description` | `string` | Содержимое, вставляется как HTML |
| `htmlDescription`, `textDescription` | `string` | Содержимое комментария в HTML или без разметки |
| `createdTimestamp` | `number` | Время в миллисекундах; по нему записи группируются по дням |
| `userId` | `number` | Автор записи |
| `isFixed` | `boolean` | Прикрепленная запись |
| `data` | `Object` | Данные о стадиях, полях, задании и способе изменения |

## Пример

```js
import { Timeline } from 'ui.timeline';

const stream = new Timeline.Stream({
    items: [
        {
            id: 1,
            action: 'item_create',
            title: 'Документ создан',
            createdTimestamp: 1757923200000,
            userId: 1,
        },
        {
            id: 2,
            action: 'stage_change',
            title: 'Стадия изменена',
            createdTimestamp: 1757930400000,
            userId: 1,
            data: {
                stageFrom: { id: 1, name: 'Черновик' },
                stageTo: { id: 2, name: 'На проверке' },
            },
        },
    ],
    users: {
        1: {
            fullName: 'Оператор склада',
            link: '/company/personal/user/1/',
            photo: null,
        },
    },
});

document.getElementById('document-timeline').appendChild(stream.render());
```

`render()` переиспользует уже созданные узлы и дорисовывает только новые записи, поэтому повторный вызов не дублирует содержимое. `getContainer()` возвращает корневой узел; до `render()` он возвращает `undefined`.

## Антипаттерны

### ❌ Время в секундах
```js
// ПЛОХО: все записи попадут в 1970 год
createdTimestamp: 1757923200
```
**Почему плохо:** лента ожидает миллисекунды; при секундах все записи собираются в один день 1970 года.
**Как надо:** передавать миллисекунды или умножать секунды на `1000`.

### ❌ Пользовательский текст в description без экранирования
```js
// ПЛОХО: XSS
description: userComment
```
**Почему плохо:** `description` и `htmlDescription` вставляются в разметку как HTML без экранирования; заголовок лента экранирует сама, а содержимое — нет.
**Как надо:** экранировать или очищать текст на сервере.

### ❌ Запись без createdTimestamp
```js
// ПЛОХО: insertItem() добавит запись, но не покажет ее
{ id: 5, action: 'comment', title: 'Комментарий' }
```
**Почему плохо:** без положительного значения времени лента не определит день записи, и `insertItem()` не покажет ее в разметке.
**Как надо:** задавать `createdTimestamp` каждой записи.

## Чек-лист

- [ ] `createdTimestamp` задан в миллисекундах для каждой записи?
- [ ] `description` и `htmlDescription` содержат только доверенную разметку?
- [ ] Авторы записей присутствуют в `users` с нужными полями?
- [ ] `action` каждой записи соответствует известному коду или своему классу?
- [ ] `render()` вызывается один раз, повторный вызов не дублирует записи?

## Связанные разделы

- @docs/ui/data/timeline-items.md — типы записей и свой класс.
- @docs/ui/data/timeline-manage.md — прикрепленные, задания и подгрузка.
- @docs/ui/data/timeline-comments.md — редактор комментариев.
