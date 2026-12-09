---
title: "Чтение направлений CRM"
description: "getCategories, getCategory, getDefaultCategory и isCategoryAvailable, а также фильтры доступных для чтения и добавления направлений."
ai_summary: "Фабрика возвращает категории и проверяет их доступность без учета прав пользователя. Для пользовательского списка применяют filterAvailableForReadingCategories и filterAvailableForAddingCategories. createDefaultCategoryIfNotExist меняет конфигурацию."
tags: [bitrix, crm, stages, categories, permissions]
---

# Чтение направлений CRM

## Описание

Сначала определите направление, затем запросите его стадии. Фабрика читает конфигурацию CRM без отбора по правам пользователя. Для пользовательского списка отдельно примените фильтры прав.

Для чтения используйте методы фабрики:

- `getCategories()` возвращает массив объектов `Category` выбранного типа;
- `getCategory($categoryId)` находит категорию по ID или возвращает `null`;
- `getDefaultCategory()` возвращает категорию по умолчанию либо `null`, если она не найдена.

Метод `isCategoryAvailable($categoryId)` проверяет существование и доступность категории для использования, включая ограничения типа. Он не проверяет права конкретного пользователя. Для списка, в котором пользователь выбирает направление для чтения, используйте `category()->filterAvailableForReadingCategories()`.

Для выбора направления при создании элемента используйте `category()->filterAvailableForAddingCategories()`. Право читать элементы направления не означает право добавлять их. При переносе существующего элемента дополнительно требуется право изменить сам элемент.

Метод `createDefaultCategoryIfNotExist()` может создать категорию или назначить существующую категорией по умолчанию. Для простого чтения используйте `getDefaultCategory()`. В смарт-процессе запрос стадий без явного ID категории также может вызвать создание направления по умолчанию.

## Границы

- Покрывает: `getCategories()`, `getCategory()`, `getDefaultCategory()`, `isCategoryAvailable()` и фильтры доступных для чтения и добавления направлений.
- Не покрывает: стадии направления и проверку доступа пользователя к элементам.
- Смежное — `@docs/modules/crm/stages/read-stages.md`; `@docs/modules/crm/stages/create-in-category.md`.

## Как выбрать

- Нужен список для чтения — `filterAvailableForReadingCategories()`.
- Нужен список для создания элемента — `filterAvailableForAddingCategories()`.
- Нужна категория по умолчанию без создания — `getDefaultCategory()`.

## Параметры

- `getCategories()` — все направления типа;
- `getCategory($categoryId)` — направление или `null`;
- `getDefaultCategory()` — направление по умолчанию;
- `isCategoryAvailable($categoryId)` — доступность без учета прав;
- `filterAvailableForReadingCategories($categories)` — доступные для чтения;
- `filterAvailableForAddingCategories($categories)` — доступные для добавления.

## Пример

Получите названия и ID направлений, доступных пользователю для чтения. Если тип не поддерживает категории, массив `$categoryData` останется пустым.

```php
$categoryData = [];
if ($factory->isCategoriesSupported())
{
    $categories = $permissions->category()->filterAvailableForReadingCategories(
        $factory->getCategories()
    );

    foreach ($categories as $category)
    {
        if (!$factory->isCategoryAvailable($category->getId()))
        {
            continue;
        }

        $categoryData[] = [
            'id' => $category->getId(),
            'name' => $category->getName(),
            'isDefault' => $category->getIsDefault(),
        ];
    }
}
```

Каждая запись массива содержит ID категории, название и признак категории по умолчанию. Перед выводом названий в HTML экранируйте их.

## Антипаттерны

### ❌ Показ всех категорий без фильтра прав
**Почему плохо:** `getCategories()` не учитывает права пользователя, поэтому в списке появятся недоступные направления.
**Как надо:** применять `filterAvailableForReadingCategories()` или `filterAvailableForAddingCategories()`.

### ❌ Чтение стадий без явного ID категории
**Почему плохо:** у смарт-процесса такой запрос может создать направление по умолчанию, то есть чтение изменит конфигурацию.
**Как надо:** сначала найти существующую категорию и передать ее ID.

## Чек-лист

- [ ] Для пользовательского списка применен фильтр доступных категорий?
- [ ] Чтение и добавление различаются через `filterAvailableForReadingCategories()` и `filterAvailableForAddingCategories()`?
- [ ] `isCategoryAvailable()` не используется как проверка прав пользователя?
- [ ] Для чтения вызывается `getDefaultCategory()`, а не `createDefaultCategoryIfNotExist()`?
- [ ] Перед чтением стадий передан явный `$categoryId`?

## Связанные разделы

- @docs/modules/crm/stages/read-stages.md — стадии направления.
- @docs/modules/crm/stages/create-in-category.md — создание элемента в направлении.
- @docs/modules/crm/permissions/check-access.md — проверка доступа.
