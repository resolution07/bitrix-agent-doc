---
title: "Группы каталога объектов"
description: "Поля группы ui.entity-catalog: id, name, icon, adviceTitle, selected, disabled, compare, isHeaderGroup, блоки групп и счетчик группы."
ai_summary: "Группу задают поля id, name, icon, tags, adviceTitle, adviceAvatar, customData, deselectable, selected, disabled, compare, isHeaderGroup. Массив блоков в groups разводит группы по спискам, isHeaderGroup поднимает группу наверх. Счетчик берется из customData.counterValue и обновляется updateGroupCounter()."
tags: [bitrix, ui, entity-catalog, javascript, groups]
---

# Группы каталога объектов

## Описание

Каждую группу задают объектом данных, а каталог выводит группы списком в левой колонке. Идентификатор группы он сопоставляет с полем `groupIds` элементов и показывает справа подходящие карточки.

## Границы

- Покрывает: поля группы — `id`, `name`, `icon`, `tags`, `adviceTitle`, `adviceAvatar`, `customData`, `deselectable`, `selected`, `disabled`, `compare`, `isHeaderGroup`.
- Не покрывает: карточки элементов и кнопку `button`, поиск и фильтры каталога.
- Смежное — `@docs/ui/data/entity-catalog.md`; элементы — `@docs/ui/data/entity-catalog-items.md`.

## Как выбрать

- Нужна группа «Недавние» — обычная группа с `isHeaderGroup`, а не `recentGroupData` и `showRecentGroup`.
- Группы нужно развести по спискам — массив блоков в `groups`; заголовочные группы поднимает `isHeaderGroup`.

## Параметры

| Поле | Тип | Описание |
| --- | --- | --- |
| `id` | `number` \| `string` | Идентификатор группы. Сравнивается со значениями `groupIds` строго, типы должны совпадать |
| `name` | `string` | Название группы в списке |
| `icon` | `string` | Значок группы разметкой, например `svg`. Вставляется как HTML, не передавайте данные пользователя |
| `tags` | `Array` | Каталог не читает. Теги для поиска задают у элемента |
| `adviceTitle` | `string` | Текст подсказки над списком элементов. Показывается, только когда группа выбрана и поиск не идет |
| `adviceAvatar` | `string` | Адрес картинки рядом с подсказкой |
| `customData` | `Object` | Произвольные данные. Каталог читает `counterValue` для счетчика |
| `deselectable` | `boolean` | Разрешает снять выбор повторным нажатием. По умолчанию `true` |
| `selected` | `boolean` | Помечает группу выбранной при открытии; каталог берет первую такую |
| `disabled` | `boolean` | Меняет оформление на неактивное, но нажатие работает |
| `compare` | `Function` | Порядок элементов внутри группы: принимает два элемента и возвращает число |
| `isHeaderGroup` | `boolean` | Выносит группу в отдельный список над основными |

Значок группы:

```js
const group = {
    id: 'acts',
    name: 'Акты',
    icon: '<svg width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="#2fc6f6"/></svg>',
};
```

Подсказку над списком элементов каталог рисует расширением `ui.advice` — блок с текстом и аватаром. Достаточно заполнить `adviceTitle`.

Массив блоков в `groups` разводит группы по отдельным спискам, между которыми остается отступ. `isHeaderGroup` поднимает группу в верхний список независимо от блока, и `showEmptyGroups` на заголовочные группы не действует — каталог показывает их даже без элементов.

Счетчик: значение берется из `customData.counterValue` и выводится, только если это целое число больше нуля. У открытого каталога счетчик меняет `updateGroupCounter(groupId, value)`; ноль скрывает метку.

## Пример

```js
const catalog = new EntityCatalog({
    groups: [
        [
            { id: 'acts', name: 'Акты' },
            { id: 'invoices', name: 'Накладные' },
        ],
        [
            { id: 'archive', name: 'Архив' },
        ],
    ],
    items: documentTemplates,
});
```

```js
const group = {
    id: 'recent',
    name: 'Недавние',
    isHeaderGroup: true,
    customData: {
        counterValue: 3,
    },
};
```

```js
catalog.updateGroupCounter('recent', 0);
```

Готовой группы «Недавние» у каталога нет. Соберите ее как обычную группу: пометьте `isHeaderGroup`, храните идентификаторы последних выбранных элементов на своей стороне и добавляйте идентификатор группы в `groupIds` этих элементов. Порядок задает `compare`:

```js
const recentGroup = {
    id: 'recent',
    name: 'Недавние',
    isHeaderGroup: true,
    compare: (firstItem, secondItem) => {
        return (recentSort.get(firstItem.id) ?? 0) - (recentSort.get(secondItem.id) ?? 0);
    },
};
```

## Антипаттерны

### ❌ Пользовательские данные в icon
```js
// ПЛОХО: XSS
groups: [{ id: 'acts', name: 'Акты', icon: userIcon }]
```
**Почему плохо:** каталог вставляет значение `icon` как HTML, поэтому данные пользователя в этом поле дают XSS.
**Как надо:** передавать только доверенную разметку, например встроенный `svg`.

### ❌ disabled у группы вместо исключения из каталога
```js
// ПЛОХО: нажатие все равно работает
groups: [{ id: 'locked', name: 'Закрытые', disabled: true }]
```
**Почему плохо:** `disabled` меняет только оформление, нажатие при этом работает; запретить выбор так нельзя.
**Как надо:** не передавать такую группу в каталог, если выбор должен быть недоступен.

### ❌ Устаревшие recentGroupData и showRecentGroup
```js
// ПЛОХО: параметры оставлены для совместимости
new EntityCatalog({ recentGroupData: {...}, showRecentGroup: true });
```
**Почему плохо:** параметры работают, но закрепляют устаревшую ветку конструктора.
**Как надо:** использовать обычную группу с полем `isHeaderGroup` — она принимает те же поля.

## Исключения и legacy

- `recentGroupData` и `showRecentGroup` оставлены для совместимости: вместо них задают обычную группу с `isHeaderGroup`.

## Чек-лист

- [ ] Тип `id` группы совпадает с типом значений `groupIds` у элементов?
- [ ] В `icon` передается только доверенная разметка, без данных пользователя?
- [ ] Счетчик выводится из `customData.counterValue` и меняется через `updateGroupCounter()`?
- [ ] Группы разведены по спискам массивом блоков, если это нужно по макету?
- [ ] Для заголовочной группы задан `isHeaderGroup`, а не устаревшие параметры?

## Связанные разделы

- @docs/ui/data/entity-catalog.md — создание каталога.
- @docs/ui/data/entity-catalog-items.md — элементы и кнопки карточек.
- @docs/ui/data/entity-catalog-popup.md — окно каталога.
