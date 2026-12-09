---
title: "Серверный Dialog и ItemCollection"
description: "Bitrix\\UI\\EntitySelector\\Dialog: addItem, addTab, getRecentItems, setHeader, load, doSearch, addError и коллекция ItemCollection."
ai_summary: "PHP Dialog — серверное представление диалога. Провайдер получает его в fillDialog, doSearch и getChildren и добавляет элементы, вкладки, заголовок, футер и ошибки. addItem и addItems пополняют коллекцию, addRecentItem и addRecentItems — вкладку недавних. ItemCollection хранит элементы и отдает их через getAll, get и toArray."
tags: [bitrix, ui, entity-selector, providers, php, dialog]
---

# Серверный Dialog и ItemCollection

## Описание

`Bitrix\UI\EntitySelector\Dialog` — серверное представление диалога. Провайдер получает объект в методах `fillDialog()`, `doSearch()` и `getChildren()` и добавляет в него элементы, вкладки, ошибки, заголовок или футер.

`ItemCollection` хранит элементы диалога на сервере. Коллекцию возвращает `Dialog::getItemCollection()`.

## Границы

- Покрывает: серверный `Dialog` — `addItem()`, `addItems()`, `addTab()`, `setHeader()`, `setFooter()`, `load()`, `doSearch()`, `addError()` и `ItemCollection`.
- Не покрывает: классы `Item`, `Tab`, `Entity`, код провайдера и клиентские методы `Dialog`.
- Смежное — `@docs/ui/entity-selector/data-providers-provider.md`: методы провайдера.
- Смежное — `@docs/ui/entity-selector/data-providers-php-item.md`: PHP-классы `Item`, `Tab`, `Entity`.

## Параметры

**Dialog**

| Метод | Что делает |
| --- | --- |
| `getId()` | Возвращает идентификатор диалога |
| `getContext()` | Возвращает контекст недавних элементов |
| `getCurrentUserId()` | Возвращает идентификатор текущего пользователя |
| `addItem(Item $item)` | Добавляет один элемент |
| `addItems(array $items)` | Добавляет массив элементов |
| `getItemCollection()` | Возвращает коллекцию элементов |
| `addRecentItem(Item $item)` | Добавляет элемент на вкладку недавних |
| `addRecentItems(array $items)` | Добавляет массив недавних элементов |
| `getRecentItems()` | Возвращает недавние элементы текущего `context` |
| `getGlobalRecentItems()` | Возвращает недавние элементы из других контекстов |
| `cleanRecentItems()` | Очищает коллекцию недавних |
| `setHeader(string $header, array $options = [])` / `getHeader()` | Заголовок диалога |
| `setFooter(string $footer, array $options = [])` / `getFooter()` | Футер диалога |
| `addTab(Tab $tab)` / `getTabs()` / `getTab(string $tabId)` | Вкладки диалога |
| `addEntity(Entity $entity)` / `getEntities()` / `getEntity(string $entityId)` | Типы объектов |
| `setCustomData(array $customData)` / `getCustomData()` | Дополнительные данные сценария |
| `load()` | Загружает данные через провайдеры |
| `doSearch(SearchQuery $searchQuery)` | Запускает серверный поиск |
| `getChildren(Item $parentItem)` | Загружает дочерние элементы |
| `setPreselectedItems(array $preselectedItems)` / `loadPreselectedItems()` | Заранее выбранные элементы |
| `shouldClearUnavailableItems()` | Признак очистки недоступных из недавних |
| `getErrors()` / `addError(EntityError $error)` | Ошибки типов объектов |
| `saveRecentItems(array $recentItems)` | Сохраняет выбранные элементы в историю |

**ItemCollection**

| Метод | Что делает |
| --- | --- |
| `add(Item $item)` | Добавляет элемент. Возвращает `false`, если такой `entityId` и `id` уже есть |
| `get(string $entityId, $itemId)` | Возвращает элемент по идентификаторам |
| `has(Item $item)` | Проверяет наличие элемента |
| `getAll()` | Возвращает массив всех элементов |
| `count()` | Возвращает количество элементов |
| `getEntityItems(string $entityId)` | Возвращает элементы одного типа |
| `toArray()` / `toJsObject()` | Сериализует элементы для клиента |

## Пример

```php
public function fillDialog(Dialog $dialog): void
{
    $dialog->addTab(new Tab([
        'id' => 'projects',
        'title' => 'Проекты',
    ]));

    $dialog->addItem(new Item([
        'id' => 1,
        'entityId' => 'project',
        'title' => 'Проект внедрения',
        'tabs' => 'projects',
    ]));
}
```

## Антипаттерны

### ❌ Добавление элемента без вкладки
```php
// ПЛОХО: элемент с tabs не появится в списке без зарегистрированной вкладки
$dialog->addItem(new Item(['id' => 1, 'entityId' => 'project', 'tabs' => 'projects']));
```
**Почему плохо:** вкладка с идентификатором `projects` не создана, и элемент не к чему привязать.
**Как надо:** сначала добавить `Tab`, затем элементы с тем же `tabs`.

### ❌ Работа с коллекцией в обход `addItem()`

```php
$dialog->getItemCollection()->add($item);
```
**Почему плохо:** элемент не пройдет общую обработку диалога и может не попасть в сериализацию.
**Как надо:** добавлять элементы методами `Dialog::addItem()` и `addItems()`.

## Чек-лист

- [ ] Элементы добавляются через `Dialog::addItem()`, а не напрямую в `ItemCollection`?
- [ ] Для элементов с `tabs` вкладка создана через `addTab()`?
- [ ] Ошибки типов объектов передаются через `addError()`, а не теряются?
- [ ] Заголовок и футер задаются методами `Dialog`, а не разметкой в провайдере?
- [ ] Провайдер заполняет диалог только в методах, которые вызывает сервер?

## Связанные разделы

- @docs/ui/entity-selector/data-providers-provider.md — методы провайдера.
- @docs/ui/entity-selector/data-providers-php-collections.md — недавние элементы.
- @docs/ui/entity-selector/data-providers-php-item.md — PHP `Item`, `Tab`, `Entity`.
