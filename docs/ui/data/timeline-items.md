---
title: "Типы записей ленты ui.timeline"
description: "Коды action item_create, stage_change, fields_change, comment, поля data stageFrom, stageTo, fields, scope, свой класс записи и способы его связать."
ai_summary: "Код action выбирает класс отрисовки: item_create — History, stage_change — StageChange, fields_change — FieldsChange, comment — Comment; неизвестный код дает History. data содержит stageFrom, stageTo, fields, item, task, scope (manual, automation, task, rest). Свой класс наследуют от Timeline.History и переопределяют renderMain()."
tags: [bitrix, ui, timeline, javascript, items, scope]
---

# Типы записей ленты ui.timeline

## Описание

Запись ленты — это объект данных, а не готовый DOM. Лента выбирает по этим данным класс отрисовки, создает запись и хранит ее у себя. Код в поле `action` сопоставляется с классом по карте типов.

## Границы

- Покрывает: коды `action` и классы `History`, `StageChange`, `FieldsChange`, `Comment`, поля `data` (`stageFrom`, `stageTo`, `fields`, `scope`), свой класс записи.
- Не покрывает: методы управления записями, события ленты.
- Смежное — `@docs/ui/data/timeline.md`; управление — `@docs/ui/data/timeline-manage.md`.

## Как выбрать

- Лента создается вашим кодом — тип задают в `itemClasses`; лента создана чужим кодом — подписка на `onAfterInit`.
- Свой класс нужен одной записи — поле `itemClassName`, а не правка карты типов.

## Параметры

| Код типа | Класс | Что показывает запись |
| --- | --- | --- |
| `item_create` | `History` | Заголовок, время и автора. Подходит для записи о создании объекта |
| `stage_change` | `StageChange` | Смену стадии и список заполненных полей |
| `fields_change` | `FieldsChange` | Только список заполненных полей |
| `comment` | `Comment` | Комментарий с кнопкой раскрытия, вложениями и меню правки |

Если кода нет в карте, используется `History`. Поле `events` лента заполняет сама — передавать его не нужно.

Поля `data` для `StageChange` и `FieldsChange`:

| Поле | Тип | Описание |
| --- | --- | --- |
| `stageFrom`, `stageTo` | `Object` | Стадии до и после изменения с полями `id` и `name` |
| `fields` | `Array` | Список заполненных полей, показывается значение `title` каждого |
| `item` | `Object` | Данные объекта до изменения; готовые классы их не выводят |
| `task` | `Object` | Задание с полями `id`, `title`, `description` |
| `scope` | `string` | Способ изменения, от него зависит значок |

Блок смены стадии рисуется, только если заданы обе стадии и их идентификаторы различаются. `scope` принимает `manual` (по умолчанию), `automation` (робот), `task` (задание) и `rest` (приложение через REST). Заголовки блоков лента подставляет сама: «Изменена стадия» и «Поля заполнены».

Свой тип: унаследуйте класс от `Timeline.History` и переопределите `renderMain()`. Метод возвращает DOM-узел с содержимым записи, а заголовок, время и аватар лента рисует сама. Внутри класса доступны `getScope()`, `isScopeManual()`, `isScopeAutomation()`, `isScopeTask()`, `isScopeRest()`, `getCreatedTime()`, `formatTime()`, `getDataForUpdate()`, `updateLayout()`.

Связать класс с кодом типа можно тремя способами: параметром `itemClasses` (`[['document_signed', DocumentSigned]]`), событием `onAfterInit` (для ленты, созданной чужим кодом) или полем `itemClassName` в данных записи. Коды `item_create`, `stage_change`, `fields_change` и `comment` переопределить через `itemClasses` нельзя.

## Пример

```js
{
    id: 3,
    action: 'stage_change',
    title: 'Стадия изменена',
    createdTimestamp: 1757934000000,
    userId: 1,
    data: {
        scope: 'automation',
        stageFrom: { id: 2, name: 'На проверке' },
        stageTo: { id: 3, name: 'Утвержден' },
        fields: [
            { title: 'Срок хранения' },
            { title: 'Приоритет' },
        ],
    },
}
```

```js
import { Tag, Text } from 'main.core';
import { Timeline } from 'ui.timeline';

class DocumentSigned extends Timeline.History
{
    renderMain()
    {
        const item = this.getItem();

        return Tag.render`
            <div class="ui-item-detail-stream-content-detail">
                ${Text.encode(item ? item.name : '')}
            </div>
        `;
    }
}
```

```js
const stream = new Timeline.Stream({
    items: documentHistory,
    itemClasses: [
        ['document_signed', DocumentSigned],
    ],
});
```

## Антипаттерны

### ❌ Переопределение стандартного кода через itemClasses
```js
// ПЛОХО: переопределение не применится
itemClasses: [['stage_change', MyStageChange]]
```
**Почему плохо:** стандартные коды лента записывает в карту типов после ваших значений, поэтому переопределить их нельзя.
**Как надо:** для своей записи выбирать другой код типа.

### ❌ Свое меню действий без закрытия
```js
// ПЛОХО: меню останется открытым
getActions() { return [{ text: 'Открыть', onclick: this.openDocument.bind(this) }]; }
```
**Почему плохо:** меню после нажатия на пункт остается открытым.
**Как надо:** закрывать его в обработчике вызовом `this.getActionsMenu().close()`.

### ❌ Подписка на onAfterInit после создания ленты
```js
// ПЛОХО: обработчик не сработает
EventEmitter.subscribe('BX.UI.Timeline.Stream:onAfterInit', handler);
```
**Почему плохо:** событие бросается в конце работы конструктора; подписка, добавленная позже, не сработает.
**Как надо:** подписываться до того, как чужой код создаст ленту.

## Чек-лист

- [ ] Свой класс наследует `Timeline.History` и переопределяет `renderMain()`?
- [ ] Стандартные коды `item_create`, `stage_change`, `fields_change`, `comment` не переопределяются?
- [ ] `scope` задан одним из значений `manual`, `automation`, `task`, `rest`?
- [ ] Блок смены стадии получает обе стадии с разными идентификаторами?
- [ ] Поле `events` не передается в данные записи?

## Связанные разделы

- @docs/ui/data/timeline.md — создание ленты и поля записи.
- @docs/ui/data/timeline-manage.md — управление записями.
- @docs/ui/data/timeline-events.md — события ленты.
