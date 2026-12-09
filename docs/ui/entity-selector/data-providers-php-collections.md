---
title: "Коллекции недавних элементов"
description: "RecentCollection и RecentItem в ui.entity-selector: add, get, clear, getByItem, поля loaded и available, сериализация в пару entityId и id."
ai_summary: "RecentCollection хранит элементы вкладки «Последние» и доступна через Dialog::getRecentItems() и getGlobalRecentItems(). RecentItem описывает один недавний элемент полями id, entityId, loaded, available и lastUseDate. При сериализации коллекция отдает только загруженные и доступные элементы, а RecentItem превращается в пару entityId и id."
tags: [bitrix, ui, entity-selector, providers, recent-items, php]
---

# Коллекции недавних элементов

## Описание

`Bitrix\UI\EntitySelector\RecentCollection` хранит элементы вкладки «Последние». Коллекции создаются автоматически и доступны в провайдере через `Dialog::getRecentItems()` и `Dialog::getGlobalRecentItems()`.

Для добавления элементов во вкладку «Последние» используйте `Dialog::addRecentItem()` или `Dialog::addRecentItems()`.

`RecentItem` представляет один элемент вкладки «Последние». Обычно объект создается внутри `Dialog::addRecentItem()` или `Dialog::addRecentItems()`.

## Границы

- Покрывает: `RecentCollection` и `RecentItem` — `add()`, `get()`, `getByItem()`, `clear()`, поля `loaded`, `available`, `lastUseDate` и сериализацию.
- Не покрывает: клиентскую вкладку `recents`, лимиты недавних и методы серверного `Dialog`.
- Смежное — `@docs/ui/entity-selector/dialog-recent-items.md`: история выбора в JavaScript.
- Смежное — `@docs/ui/entity-selector/data-providers-php-dialog.md`: методы серверного `Dialog`.

## Как выбрать

- Если нужна история текущего сценария — используйте `Dialog::getRecentItems()`.
- Если нужна история других контекстов — используйте `Dialog::getGlobalRecentItems()`.

## Параметры

**RecentCollection**

| Метод | Что делает |
| --- | --- |
| `add(RecentItem $recentItem)` | Добавляет элемент, если такого еще нет |
| `get(string $entityId, $itemId)` | Возвращает элемент по идентификаторам |
| `has(RecentItem $recentItem)` | Проверяет наличие элемента |
| `clear()` | Очищает коллекцию |
| `getByItem(Item $item)` | Возвращает недавний элемент по элементу диалога |
| `getAll()` | Возвращает массив недавних элементов |
| `count()` | Возвращает количество элементов |
| `getEntityItems(string $entityId)` | Возвращает недавние элементы одного типа |

**Поля RecentItem**

| Поле | Тип | Что делает |
| --- | --- | --- |
| `id` | `string` или `int` | Идентификатор элемента внутри типа объекта |
| `entityId` | `string` | Идентификатор типа объекта. Приводится к нижнему регистру |
| `loaded` | `boolean` | Помечает элемент как загруженный |
| `available` | `boolean` | Помечает элемент как доступный для показа |
| `lastUseDate` | `int` | Дата последнего выбора элемента |

**Методы RecentItem**

| Метод | Что делает |
| --- | --- |
| `getId()` / `getEntityId()` | Идентификация элемента |
| `getLastUseDate()` / `setLastUseDate(int $lastUseDate)` | Дата последнего выбора |
| `isLoaded()` / `setLoaded(bool $flag)` | Признак загрузки |
| `isAvailable()` / `setAvailable(bool $flag)` | Доступность для показа |

При сериализации коллекция возвращает только элементы, для которых `RecentItem::isLoaded()` и `RecentItem::isAvailable()` возвращают `true`. `RecentItem` при сериализации возвращает пару `[entityId, id]`.

## Пример

```php
public function fillDialog(Dialog $dialog): void
{
    foreach ($dialog->getRecentItems() as $recentItem)
    {
        $item = $this->loadItem($recentItem->getId());

        if ($item !== null)
        {
            $dialog->addItem($item);
        }
    }
}
```

## Антипаттерны

### ❌ Добавление недоступного элемента в недавние
```php
// ПЛОХО: элемент помечен как доступный, хотя пользователь его не видит
$recentItem->setAvailable(true);
```
**Почему плохо:** коллекция сериализует только доступные элементы. Неверный флаг скрывает реальную проверку прав или, наоборот, показывает лишнее.
**Как надо:** выставлять `available` по результату проверки доступа.

### ❌ Ручная сборка пар `[entityId, id]` вместо `RecentItem`

```php
$recentItems = [['user', 1]];
```
**Почему плохо:** теряются `lastUseDate`, `loaded` и `available`, и история недавних работает непредсказуемо.
**Как надо:** использовать `Dialog::addRecentItem()` и объект `RecentItem`.

### ❌ Очистка всей коллекции вместо одного элемента

```php
$dialog->cleanRecentItems();
```
**Почему плохо:** `clear()` удаляет всю историю контекста, а не конкретную запись.
**Как надо:** удалять отдельные элементы через провайдер или не добавлять недоступные.

## Чек-лист

- [ ] Элементы добавляются через `Dialog::addRecentItem()`, а не вручную собранными парами?
- [ ] Флаг `available` выставляется по результату проверки доступа?
- [ ] Коллекция не очищается целиком там, где нужно удалить один элемент?
- [ ] `loaded` и `available` выставлены так, что элемент попадает в сериализацию?

## Связанные разделы

- @docs/ui/entity-selector/dialog-recent-items.md — история в JavaScript.
- @docs/ui/entity-selector/data-providers-php-dialog.md — методы `Dialog`.
- @docs/ui/entity-selector/data-providers-provider.md — провайдер и `context`.
