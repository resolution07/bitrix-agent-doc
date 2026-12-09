---
title: "Класс Item в Dialog"
description: "JS-класс Item: методы getId, getEntityId, select, deselect, lock, setTitle, setAvatar, createNode и createTag для элемента диалога."
ai_summary: "new Item(itemOptions) создает элемент; id и entityId обязательны, иначе конструктор выбрасывает исключение. Item хранит данные элемента, а не DOM-узел. Методы select и deselect меняют выбор, lock и unlock блокируют элемент, createNode создает DOM-узел в вкладке, createTag возвращает параметры тега для TagSelector."
tags: [bitrix, ui, entity-selector, dialog, item, javascript]
---

# Класс Item в Dialog

## Описание

`new Item(itemOptions)` создает элемент. Параметры `id` и `entityId` обязательны, иначе конструктор выбрасывает исключение.

`Item` хранит данные элемента, а `ItemNode` представляет его DOM-узел в конкретной вкладке или на конкретном уровне дерева. Обычно к `ItemNode` обращаются для работы с деревом, фокусом, раскрытием дочерних элементов или собственным отображением узла.

## Границы

- Покрывает: JS-класс `Item` — `getId()`, `getEntityId()`, `select()`, `deselect()`, `lock()`, `setTitle()`, `createNode()`, `createTag()`.
- Не покрывает: структуру `ItemOptions` и DOM-узел `ItemNode`.
- Смежное — `@docs/ui/entity-selector/dialog-item-options.md`: параметры элемента.
- Смежное — `@docs/ui/entity-selector/dialog-itemnode-class.md`: DOM-узел элемента.

## Как выбрать

- Если нужно изменить данные элемента на всех вкладках — используйте методы `Item`.
- Если нужно управлять отображением конкретной ветки — используйте методы `ItemNode`.

## Параметры

**Идентификация и данные**

| Метод | Что делает |
| --- | --- |
| `getId()` | Возвращает идентификатор элемента |
| `getEntityId()` | Возвращает идентификатор типа объекта |
| `getEntityType()` | Возвращает тип элемента внутри объекта |
| `getEntity()` | Возвращает тип объекта `Entity` |
| `getDialog()` | Возвращает диалог, к которому привязан элемент |
| `getTitle()` / `setTitle(title)` | Заголовок элемента |
| `getSubtitle()` / `setSubtitle(subtitle)` | Подзаголовок |
| `getSupertitle()` / `setSupertitle(supertitle)` | Текст над заголовком |
| `getCaption()` / `setCaption(caption)` | Подпись элемента |
| `getAvatar()` / `setAvatar(avatar)` | Путь к аватару |
| `getTextColor()` / `setTextColor(color)` | Цвет текста |
| `getLink()` / `setLink(link)` | Ссылка элемента |
| `getBadges()` / `setBadges(badges)` | Бейджи элемента |

**Выбор и состояние**

| Метод | Что делает |
| --- | --- |
| `select(selectOptions)` | Выбирает элемент |
| `deselect(deselectOptions)` | Снимает выбор |
| `isSelected()` | Возвращает `true`, если элемент выбран |
| `lock()` / `unlock()` / `isLocked()` | Блокировка элемента |
| `setDeselectable(flag)` / `isDeselectable()` | Возможность снять выбор |
| `setSearchable(flag)` / `isSearchable()` | Участие в поиске |
| `setSaveable(flag)` / `isSaveable()` | Сохранение в недавних |
| `setHidden(flag)` / `isHidden()` | Видимость элемента |
| `setContextSort(sort)` / `getContextSort()` | Сортировка в текущем контексте |
| `setGlobalSort(sort)` / `getGlobalSort()` | Глобальная сортировка |
| `setSort(sort)` / `getSort()` | Пользовательская сортировка |

**DOM и теги**

| Метод | Что делает |
| --- | --- |
| `createNode(nodeOptions)` | Создает DOM-узел элемента |
| `removeNode(node)` | Удаляет DOM-узел |
| `getNodes()` | Возвращает DOM-узлы элемента |
| `createTag()` | Создает набор параметров для тега в `TagSelector` |
| `getCustomData()` / `setCustomData(property, value)` | Пользовательские данные |

## Пример

```js
const item = dialog.addItem({
    id: 7,
    entityId: 'project',
    title: 'Поддержка сайта',
});

item.setSubtitle('Договор поддержки');
item.select();
```

## Антипаттерны

### ❌ Создание `Item` без `entityId`
```js
// ПЛОХО: конструктор выбросит исключение
const item = new Item({ id: 1, title: 'Проект' });
```
**Почему плохо:** `id` и `entityId` — обязательные параметры класса. Без типа объекта элемент нельзя связать с диалогом, тегом и историей.
**Как надо:** передавать оба параметра и использовать `dialog.addItem()`, чтобы элемент попал в диалог.

### ❌ Работа с `ItemNode` как с элементом

```js
node.setTitle('Новое название');
```
**Почему плохо:** один элемент может иметь несколько узлов на разных вкладках; изменение узла не меняет данные элемента.
**Как надо:** данные менять через `Item`, а через `ItemNode` управлять отображением конкретной ветки.

### ❌ `setHidden(true)` для фильтрации выдачи

```js
item.setHidden(true);
```
**Почему плохо:** элемент остается в диалоге и может участвовать в поиске и истории.
**Как надо:** не добавлять элемент или исключать его фильтром провайдера.

## Чек-лист

- [ ] `Item` создается с `id` и `entityId`?
- [ ] Элемент добавляется через `dialog.addItem()`, а не конструктором напрямую?
- [ ] Данные меняются через `Item`, а отображение ветки — через `ItemNode`?
- [ ] Для фильтрации используется провайдер, а не `setHidden(true)`?

## Связанные разделы

- @docs/ui/entity-selector/dialog-item-options.md — параметры элемента.
- @docs/ui/entity-selector/dialog-itemnode-class.md — DOM-узел элемента.
- @docs/ui/entity-selector/tag-selector.md — тег, созданный из элемента.
