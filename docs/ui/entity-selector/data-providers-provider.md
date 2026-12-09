---
title: "Создание провайдера данных"
description: "BaseProvider в ui.entity-selector: isAvailable, getItems, fillDialog, doSearch, getPreselectedItems, getChildren и handleBeforeItemSave."
ai_summary: "Класс провайдера наследуется от Bitrix\\UI\\EntitySelector\\BaseProvider и минимально реализует isAvailable() и getItems(). fillDialog() добавляет вкладки и элементы при загрузке, doSearch() — результаты поиска, getPreselectedItems() — сохраненные значения. isAvailable() должен учитывать права текущего пользователя."
tags: [bitrix, ui, entity-selector, providers, php, baseprovider]
---

# Создание провайдера данных

## Описание

Класс провайдера наследуется от `Bitrix\UI\EntitySelector\BaseProvider`. Минимально он должен реализовать `isAvailable()` и `getItems()`.

`isAvailable()` должен учитывать права текущего пользователя. Если метод вернет `false`, серверная часть не использует провайдер.

`getPreselectedItems()` возвращает элементы, которые уже сохранены в форме и должны отображаться как выбранные. Метод используют, когда сохраненное значение нужно показать в интерфейсе, но элемент не должен попадать в обычный список выбора: например, при редактировании записи можно показать ранее выбранного уволенного сотрудника.

## Границы

- Покрывает: `BaseProvider` — `isAvailable()`, `getItems()`, `fillDialog()`, `doSearch()`, `getPreselectedItems()`, `getChildren()` и `handleBeforeItemSave()`.
- Не покрывает: регистрацию типа объекта, фильтры и серверный `Dialog`.
- Смежное — `@docs/ui/entity-selector/data-providers.md`: регистрация типа объекта.
- Смежное — `@docs/ui/entity-selector/data-providers-php-dialog.md`: серверный `Dialog`.

## Как выбрать

- Если элементы нужны по конкретным идентификаторам — реализуйте `getItems()`.
- Если список показывается при открытии диалога — реализуйте `fillDialog()`.
- Если сохраненное значение нужно показать как выбранное — реализуйте `getPreselectedItems()`.

## Параметры

| Метод | Что делает |
| --- | --- |
| `isAvailable()` | Возвращает `true`, если провайдер доступен пользователю и сценарию |
| `getItems(array $ids)` | Возвращает массив `Item` для переданных идентификаторов |
| `getPreselectedItems(array $ids)` | Возвращает заранее выбранные элементы |
| `getOptions()` | Возвращает параметры провайдера |
| `getOption(string $option, $defaultValue = null)` | Возвращает один параметр или значение по умолчанию |
| `fillDialog(Dialog $dialog)` | Добавляет вкладки и элементы при загрузке |
| `getChildren(Item $parentItem, Dialog $dialog)` | Добавляет дочерние элементы дерева |
| `doSearch(SearchQuery $searchQuery, Dialog $dialog)` | Добавляет найденные элементы |
| `handleBeforeItemSave(Item $item)` | Изменяет элемент перед сохранением в недавних |

## Пример

```php
<?php

namespace My\Module\Integration\UI\EntitySelector;

use Bitrix\UI\EntitySelector\BaseProvider;
use Bitrix\UI\EntitySelector\Dialog;
use Bitrix\UI\EntitySelector\Item;
use Bitrix\UI\EntitySelector\SearchQuery;
use Bitrix\UI\EntitySelector\Tab;

final class ProjectProvider extends BaseProvider
{
    private const ITEMS = [
        1 => 'Проект внедрения',
        2 => 'Поддержка сайта',
    ];

    public function isAvailable(): bool
    {
        return true;
    }

    public function getItems(array $ids): array
    {
        $items = [];

        foreach ($ids as $id)
        {
            if (!isset(self::ITEMS[$id]))
            {
                continue;
            }

            $items[] = new Item([
                'id' => $id,
                'entityId' => 'project',
                'title' => self::ITEMS[$id],
                'tabs' => 'projects',
            ]);
        }

        return $items;
    }

    public function fillDialog(Dialog $dialog): void
    {
        $dialog->addTab(new Tab([
            'id' => 'projects',
            'title' => 'Проекты',
        ]));

        foreach (self::ITEMS as $id => $title)
        {
            $dialog->addItem(new Item([
                'id' => $id,
                'entityId' => 'project',
                'title' => $title,
                'tabs' => 'projects',
            ]));
        }
    }
}
```

Разная выдача для выбранных и доступных элементов:

```php
public function getPreselectedItems(array $ids): array
{
    return $this->loadUsers($ids, [
        'includeInactive' => true,
    ]);
}

public function getItems(array $ids): array
{
    return $this->loadUsers($ids, [
        'activeOnly' => true,
    ]);
}
```

## Антипаттерны

### ❌ `isAvailable()` всегда `true` без проверки прав
```php
// ПЛОХО: провайдер доступен любому пользователю
public function isAvailable(): bool
{
    return true;
}
```
**Почему плохо:** проверка прав — ответственность провайдера. Без нее пользователь получит элементы, которые ему не положены.
**Как надо:** проверять права текущего пользователя и возвращать `false`, если сценарий недоступен.

### ❌ `fillDialog()` без вкладки

```php
$dialog->addItem(new Item([
    'id' => 1,
    'entityId' => 'project',
    'tabs' => 'projects',
]));
```
**Почему плохо:** элементы добавляются в диалог, но не появляются в обычном списке, если у них указан `tabs`.
**Как надо:** добавлять вкладку через `Tab` и привязывать к ней элементы.

### ❌ Возврат массива вместо `Item`

```php
return [['id' => 1, 'entityId' => 'project', 'title' => 'Проект']];
```
**Почему плохо:** методы провайдера ожидают объекты `Item`; массивы не сериализуются в клиентское представление.
**Как надо:** создавать `new Item([...])` и передавать объекты.

## Чек-лист

- [ ] `isAvailable()` проверяет права текущего пользователя?
- [ ] `fillDialog()` создает вкладку до добавления элементов с `tabs`?
- [ ] Методы провайдера возвращают объекты `Item`, а не массивы?
- [ ] `getPreselectedItems()` возвращает сохраненные значения, включая недоступные в обычном списке?
- [ ] Параметры читаются через `getOption()`, а не напрямую из массива?

## Связанные разделы

- @docs/ui/entity-selector/data-providers.md — регистрация типа объекта.
- @docs/ui/entity-selector/data-providers-php-dialog.md — серверный `Dialog`.
- @docs/ui/entity-selector/data-providers-php-item.md — PHP `Item`, `Tab`, `Entity`.
