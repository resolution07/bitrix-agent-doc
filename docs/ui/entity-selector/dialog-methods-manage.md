---
title: "Методы Dialog: вкладки, типы объектов и вид"
description: "Методы Dialog для вкладок, типов объектов, заголовка и футера, недавних элементов, TagSelector, внешнего вида и служебных данных."
ai_summary: "Dialog.addTab и selectTab управляют вкладками, addEntity и getEntity — типами объектов, getHeader и setFooter — шапкой и подвалом. Недавние элементы настраивают setPreselectedItems, setUndeselectedItems и setRecentItemsLimit. Связь с TagSelector задают getTagSelector и isTagSelectorInside, внешний вид — setShowAvatars, setWidth, setHeight и setCacheable."
tags: [bitrix, ui, entity-selector, dialog, methods, tabs, appearance, javascript]
---

# Методы Dialog: вкладки, типы объектов и вид

## Описание

Вторая группа методов `Dialog` управляет вкладками, типами объектов, заголовком и футером, недавними и заранее выбранными элементами, связью с `TagSelector`, внешним видом и служебными данными.

## Границы

- Покрывает: методы `Dialog` для вкладок, типов объектов, заголовка и футера, недавних, связи с `TagSelector`, вида и служебных данных.
- Не покрывает: управление окном, загрузку данных, элементы и поиск.
- Смежное — `@docs/ui/entity-selector/dialog-methods.md`: окно, данные и поиск.
- Смежное — `@docs/ui/entity-selector/dialog-tab-class.md`: методы `Tab`.

## Как выбрать

- Если тип объекта должен остаться, а элементы нет — вызывайте `removeEntityItems()`.
- Если тип объекта больше не нужен — вызывайте `removeEntity()`.

## Параметры

**Вкладки**

| Метод | Что делает |
| --- | --- |
| `addTab(tab)` | Регистрирует вкладку. Возвращает `Tab` |
| `getTabs()` | Возвращает все вкладки |
| `getTab(id)` | Возвращает вкладку по `id` |
| `getRecentTab()` | Возвращает системную вкладку недавних |
| `getSearchTab()` | Возвращает вкладку поиска |
| `getActiveTab()` | Возвращает активную вкладку |
| `selectTab(id)` | Переключает диалог на вкладку с указанным `id` |
| `selectFirstTab(onlyVisible)` | Переключает на первую вкладку |
| `selectLastTab(onlyVisible)` | Переключает на последнюю вкладку |
| `getNextTab(onlyVisible)` | Возвращает следующую вкладку рядом с активной |
| `getPreviousTab(onlyVisible)` | Возвращает предыдущую вкладку |
| `removeTab(id)` | Удаляет вкладку и ее содержимое |
| `expandLabels(animate)` | Разворачивает подписи вкладок |
| `collapseLabels(animate)` | Сворачивает подписи вкладок |

**Типы объектов**

| Метод | Что делает |
| --- | --- |
| `addEntity(entity)` | Регистрирует тип объекта. Возвращает `Entity` |
| `getEntity(id)` | Возвращает тип объекта по `id` |
| `hasEntity(id)` | Проверяет наличие типа объекта |
| `getEntities()` | Возвращает все типы объектов |
| `removeEntity(id)` | Удаляет тип объекта вместе с элементами |
| `removeEntityItems(id)` | Удаляет только элементы типа |

**Заголовок и футер**

| Метод | Что делает |
| --- | --- |
| `getHeader()` | Возвращает заголовок диалога |
| `setHeader(content, options)` | Задает заголовок |
| `getActiveHeader()` | Возвращает заголовок активной вкладки |
| `getFooter()` | Возвращает футер диалога |
| `setFooter(content, options)` | Задает футер |
| `getActiveFooter()` | Возвращает футер активной вкладки |

**Недавние и заранее выбранные элементы**

| Метод | Что делает |
| --- | --- |
| `setPreselectedItems(itemIds)` | Задает список заранее выбранных элементов |
| `getPreselectedItems()` | Возвращает этот список |
| `setUndeselectedItems(itemIds)` | Задает элементы, с которых нельзя снять выбор |
| `setRecentItemsLimit(limit)` | Задает лимит недавних |
| `getRecentItemsLimit()` | Возвращает лимит недавних |
| `shouldClearUnavailableItems()` | Проверяет очистку недоступных из недавних |
| `saveRecentItem(item)` | Сохраняет элемент как недавний для контекста |

**Связь с TagSelector**

| Метод | Что делает |
| --- | --- |
| `getTagSelector()` | Возвращает связанный `TagSelector` |
| `setTagSelector(tagSelector)` | Задает связанный `TagSelector` |
| `getTagSelectorMode()` | Возвращает режим связи: `INSIDE`, `OUTSIDE` или `null` |
| `isTagSelectorInside()` | Проверяет, что `TagSelector` внутри диалога |
| `isTagSelectorOutside()` | Проверяет, что `TagSelector` вне диалога |
| `getTagSelectorQuery()` | Возвращает текст в поле связанного `TagSelector` |

**Внешний вид и служебные данные**

| Метод | Что делает |
| --- | --- |
| `isMultiple()` | Проверяет множественный выбор |
| `setTargetNode(node)` / `getTargetNode()` | Задает и возвращает узел привязки |
| `setShowAvatars(flag)` / `shouldShowAvatars()` | Управляет показом аватаров |
| `isCompactView()` | Проверяет компактный режим |
| `setAutoHide(flag)` / `isAutoHide()` | Управляет автоскрытием |
| `setHideByEsc(flag)` / `shouldHideByEsc()` | Управляет закрытием по Esc |
| `setHideOnSelect(flag)` / `shouldHideOnSelect()` | Управляет закрытием после выбора |
| `getWidth()` / `setWidth(width)` | Ширина диалога |
| `getHeight()` / `setHeight(height)` | Высота диалога |
| `getId()` / `getContext()` | Идентификатор и контекст |
| `setCustomData(property, value)` / `getCustomData(property)` | Пользовательские данные |
| `showLoader()` / `hideLoader()` / `destroyLoader()` | Индикатор загрузки |
| `getContainer()` и `get*Container()` | DOM-контейнеры диалога |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    id: 'project-dialog',
    tabs: [{ id: 'projects', title: 'Проекты' }],
});

dialog.addItem({
    id: 1,
    entityId: 'project',
    title: 'Проект внедрения',
    tabs: 'projects',
});

dialog.selectTab('projects');
dialog.setHeader('Выберите проект');
dialog.show();
```

## Антипаттерны

### ❌ `removeEntity(id)` вместо `removeEntityItems(id)`
```js
// ПЛОХО: удаляется сам тип объекта вместе с настройками
dialog.removeEntity('project');
```
**Почему плохо:** исчезает не только список элементов, но и зарегистрированный тип объекта. Повторная загрузка и поиск по этому типу перестанут работать.
**Как надо:** очищать только элементы методом `removeEntityItems('project')`, если тип должен остаться.

### ❌ `selectTab()` до регистрации вкладки
```js
// ПЛОХО: вкладки projects еще нет в диалоге
dialog.selectTab('projects');
dialog.addTab({ id: 'projects', title: 'Проекты' });
```
**Почему плохо:** `selectTab()` переключает диалог на вкладку, которую он еще не знает. Окно останется на прежней вкладке или покажет пустое содержимое.
**Как надо:** сначала вызывать `addTab()`, затем `selectTab()` с тем же `id`.

## Чек-лист

- [ ] Для очистки списка используется `removeEntityItems()`, а не `removeEntity()`?
- [ ] `selectTab()` вызывается после `addTab()` с тем же `id`?
- [ ] `setPreselectedItems()` получает пары `[entityId, id]`?
- [ ] `setRecentItemsLimit()` не превышает серверное ограничение?
- [ ] Ширина и высота задаются методами диалога, а не обходом DOM?

## Связанные разделы

- @docs/ui/entity-selector/dialog-methods.md — окно, данные и поиск.
- @docs/ui/entity-selector/dialog-tab-class.md — методы `Tab`.
- @docs/ui/entity-selector/tag-selector.md — связь с полем тегов.
