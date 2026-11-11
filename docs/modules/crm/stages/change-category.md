---
title: "Перенос элемента между направлениями"
description: "Смена CATEGORY_ID и STAGE_ID одной операцией, проверка целевого направления, подбор стадии по семантике и проверка сохраненной пары."
ai_summary: "Для переноса задают CATEGORY_ID и STAGE_ID одному объекту Item и запускают одну операцию. Нужны право изменить элемент и право добавлять в целевое направление. Без STAGE_ID CRM подбирает стадию по семантике."
tags: [bitrix, crm, stages, category, move]
---

# Перенос элемента между направлениями

## Описание

Для переноса выберите новое направление и стадию именно этого направления. Задайте `CATEGORY_ID` и `STAGE_ID` одному объекту `Item`, затем запустите одну операцию изменения. Перенос не меняет тип и ID элемента.

Пользователю нужны право изменить исходный элемент и право добавлять элементы в целевое направление. Проверка `canChangeStage()` относится к переходам внутри направления. При смене категории CRM использует отдельную проверку доступа к целевому направлению.

Проверяйте целевую категорию до изменения объекта `Item`. После выбора стадии передайте оба значения одной операции.

При смене направления без подходящего `STAGE_ID` CRM пытается подобрать первую стадию нового направления с той же семантикой. Семантику определяет код, который находится в объекте `Item` перед обработкой. Если оставить прежний код успешной стадии, CRM ищет успешную стадию нового направления. Если задать неизвестный код, CRM использует семантику `PROCESS`.

Автоматический подбор не сопоставляет стадии по названиям. Если подходящей стадии нет, обработчик возвращает ошибку. Передайте существующий код целевой стадии в `setStageId()`, чтобы приложение определяло результат переноса.

Обязательность полей при смене направления проверяется иначе: включается проверка только изменяемых полей. Если приложение должно обеспечить заполненность всех полей нового этапа, проверьте это отдельным бизнес-правилом до переноса.

## Параметры

- `$targetCategoryId` — целевое направление, для основного направления сделок допустим `0`;
- `$targetStageId` — стадия целевого направления;
- `getStageFromCategory($targetCategoryId, $targetStageId)` — принадлежность стадии;
- `canAddItems($category)` — право добавлять в направление;
- `setCategoryId()`, `setStageId()` — значения одной операции.

## Пример

Перенесите сделку или элемент смарт-процесса `$itemId` в `$targetCategoryId` и `$targetStageId`.

```php
if (!$factory->isCategoriesSupported() || !$factory->isStagesEnabled())
{
    throw new \RuntimeException('Для примера нужны направления и включенные стадии');
}

$items = $factory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => $itemId],
    'limit' => 1,
], $userId);
$item = $items[0] ?? null;
if ($item === null || !$permissions->item()->canUpdateItem($item))
{
    throw new \RuntimeException('Элемент недоступен для изменения');
}

if ($item->getCategoryId() === $targetCategoryId)
{
    throw new \RuntimeException('Для текущего направления используйте переход стадии');
}

$targetCategory = $factory->getCategory($targetCategoryId);
if (
    $targetCategory === null
    || !$factory->isCategoryAvailable($targetCategoryId)
    || !$permissions->category()->canAddItems($targetCategory)
)
{
    throw new \RuntimeException('Целевое направление недоступно для добавления');
}

if ($factory->getStageFromCategory($targetCategoryId, $targetStageId) === null)
{
    throw new \RuntimeException('Стадия не принадлежит целевому направлению');
}

$item->setCategoryId($targetCategoryId);
$item->setStageId($targetStageId);

$context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
$result = $factory->getUpdateOperation($item, $context)->launch();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Перенос только через `setCategoryId()`
**Почему плохо:** CRM подберет стадию по семантике, и результат может не совпасть с ожидаемым.
**Как надо:** передавать существующий `STAGE_ID` целевого направления.

### ❌ Проверка `canChangeStage()` вместо права на целевое направление
**Почему плохо:** метод относится к переходам внутри направления, а для смены категории CRM использует отдельную проверку.
**Как надо:** проверять `category()->canAddItems()` и доступность категории.

### ❌ Ожидание полной проверки обязательных полей
**Почему плохо:** при смене категории проверяются только изменяемые обязательные поля, поэтому полнота данных нового этапа не гарантируется.
**Как надо:** проверять заполненность полей отдельным правилом до переноса.

## Связанные разделы

- @docs/modules/crm/stages/change-stage.md — переход внутри направления.
- @docs/modules/crm/stages/read-categories.md — доступные направления.
- @docs/modules/crm/architecture/operation-lifecycle.md — этапы операции.
