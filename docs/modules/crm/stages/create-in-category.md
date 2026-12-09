---
title: "Создание элемента в выбранном направлении"
description: "setCategoryId, setStartStageIdPermittedForUser и canAddInStage: выбор направления, начальной стадии и проверка права добавления перед операцией."
ai_summary: "У нового элемента сначала задают направление через setCategoryId, затем выбирают начальную стадию. setStartStageIdPermittedForUser ставит первую доступную стадию и возвращает ее код или null. При стадиях, выключенных у типа, вызов пропускают."
tags: [bitrix, crm, stages, create, category, startstage]
---

# Создание элемента в выбранном направлении

## Описание

У нового элемента сначала задайте направление через `setCategoryId()`, затем выберите начальную стадию. Метод `setStartStageIdPermittedForUser($item, $userId)` устанавливает первую стадию направления, в которой пользователю разрешено добавление, и возвращает ее код. Если подходящей стадии нет, метод возвращает `null`.

Метод предназначен для нового элемента. Для существующего элемента он не подбирает другую стадию, а возвращает текущую. Если стадии выключены, пропустите вызов и создайте элемент без `STAGE_ID`.

Перед созданием проверьте доступность направления: `getCategory()` вернул объект, `isCategoryAvailable()` — `true`, `category()->canAddItems()` — разрешение пользователю. Операция повторно проверит права и обязательные поля.

## Границы

- Покрывает: создание элемента в направлении: `setCategoryId()`, `setStartStageIdPermittedForUser()`, `canAddInStage()`, проверку `canAddItems()`.
- Не покрывает: общий порядок создания элемента и чтение направлений.
- Смежное — `@docs/modules/crm/items/create-item.md`; `@docs/modules/crm/stages/read-categories.md`.

## Как выбрать

- Нужна первая доступная пользователю стадия — `setStartStageIdPermittedForUser()`.
- Нужна конкретная начальная стадия — проверьте `canAddInStage()` и задайте `setStageId()`.
- У типа выключены стадии — не задавайте `STAGE_ID` вовсе.

## Параметры

- `setCategoryId($categoryId)` — направление нового элемента;
- `setStartStageIdPermittedForUser($item, $userId)` — код начальной стадии или `null`;
- `canAddInStage($entityTypeId, $categoryId, $stageId)` — право добавить в конкретную стадию;
- `setStageId($stageId)` — явная начальная стадия;
- `getAddOperation($item, $context)->launch()` — сохранение.

## Пример

Создайте сделку в направлении `$categoryId`, выбранном из доступных для добавления.

```php
if (!$factory->isCategoriesSupported())
{
    throw new \RuntimeException('Тип не поддерживает направления');
}

$category = $factory->getCategory($categoryId);
if (
    $category === null
    || !$factory->isCategoryAvailable($categoryId)
    || !$permissions->category()->canAddItems($category)
)
{
    throw new \RuntimeException('Добавление в направление недоступно');
}

$item = $factory->createItem();
$item->setCategoryId($categoryId);
$item->set(\Bitrix\Crm\Item::FIELD_NAME_TITLE, 'Новая сделка');

if ($factory->isStagesEnabled())
{
    $startStageId = $factory->setStartStageIdPermittedForUser($item, $userId);
    if ($startStageId === null)
    {
        throw new \RuntimeException('Нет доступной начальной стадии');
    }
}

$context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
$result = $factory->getAddOperation($item, $context)->launch();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$itemId = $item->getId();
```

Если правило приложения требует конкретной начальной стадии, выберите ее через `getStageFromCategory()` и проверьте право добавления методом `stage()->canAddInStage($entityTypeId, $categoryId, $stageId)`. При `false` остановите добавление, при `true` задайте код через `setStageId($stageId)`. В таком сценарии не вызывайте `setStartStageIdPermittedForUser()`.

## Антипаттерны

### ❌ Запуск добавления без проверки доступных направлений
**Почему плохо:** право читать направление не означает право добавлять в него, и операция завершится отказом после подготовки данных.
**Как надо:** проверять `canAddItems()` до создания элемента.

### ❌ Одновременный вызов `setStartStageIdPermittedForUser()` и `setStageId()`
**Почему плохо:** первый метод сам выбирает стадию и перезапишет заданное значение, поэтому результат окажется неожиданным.
**Как надо:** выбрать один способ: автоматический подбор или явную стадию с проверкой `canAddInStage()`.

### ❌ Создание элемента с `STAGE_ID` при выключенных стадиях
**Почему плохо:** тип без стадий не поддерживает поле, и значение будет проигнорировано или вызовет ошибку.
**Как надо:** проверять `isStagesEnabled()` и пропускать установку стадии.

## Чек-лист

- [ ] Направление проверено через `getCategory()`, `isCategoryAvailable()` и `canAddItems()`?
- [ ] `setCategoryId()` вызван до выбора начальной стадии?
- [ ] `setStartStageIdPermittedForUser()` и `setStageId()` не вызываются вместе?
- [ ] При выключенных стадиях `STAGE_ID` не задается?
- [ ] Результат `getAddOperation()->launch()` проверен через `isSuccess()`?

## Связанные разделы

- @docs/modules/crm/items/create-item.md — общий порядок создания.
- @docs/modules/crm/stages/read-categories.md — доступные направления.
- @docs/modules/crm/fields/required-fields.md — обязательные поля.
