---
title: "Смена стадии элемента CRM"
description: "canChangeStage и setStageId: проверка принадлежности стадии направлению, права изменения и права перехода, обязательные поля и проверка результата."
ai_summary: "Переход внутри направления выполняют через setStageId и getUpdateOperation. Перед записью проверяют принадлежность стадии, право изменить элемент и право перехода. Неверный код стадии не всегда возвращает ошибку."
tags: [bitrix, crm, stages, changestage, transition]
---

# Смена стадии элемента CRM

## Описание

Переход внутри направления выполняйте через `setStageId()` и `getUpdateOperation()`. Перед записью проверьте три условия:

1. Стадия относится к текущему направлению.
2. Пользователь может изменить элемент.
3. Пользователю разрешен переход из текущей стадии в выбранную.

Метод `item()->canChangeStage($itemIdentifier, $fromStageId, $toStageId)` проверяет право перехода. Объект `Bitrix\Crm\ItemIdentifier` задает тип, ID и категорию элемента и создается через `ItemIdentifier::createByItem($item)`. Аргументы `$fromStageId` и `$toStageId` — строковые коды исходной и целевой стадий.

При смене стадии могут потребоваться поля, обязательные для нового этапа. После задания стадии получите их список методом `getRequiredFields()` операции и заполните до `launch()`. Не отключайте проверки обязательных полей и прав, чтобы принудительно завершить переход.

Неверный код стадии не всегда приводит к ошибке операции. Если направление существующего элемента не меняется, обработчик стадии может восстановить прежнее значение. Поэтому проверяйте код через `getStageFromCategory()` и после операции подтверждайте фактическую стадию повторным чтением.

## Границы

- Покрывает: переход внутри направления: `setStageId()`, `getStageFromCategory()`, `canUpdateItem()`, `canChangeStage()`, `getRequiredFields()`.
- Не покрывает: перенос между направлениями и чтение стадий с семантикой.
- Смежное — `@docs/modules/crm/stages/read-stages.md`; `@docs/modules/crm/stages/change-category.md`.

## Как выбрать

- Нужен переход внутри направления — `setStageId()` и `getUpdateOperation()` фабрики.
- Нужен список допустимых переходов — переберите стадии и примените `canChangeStage()` к каждой.

## Параметры

- `$targetStageId` — строковый код целевой стадии;
- `getStageFromCategory($categoryId, $stageId)` — принадлежность направлению;
- `canUpdateItem($item)` — право изменить элемент;
- `canChangeStage($identifier, $fromStageId, $toStageId)` — право перехода;
- `setStageId($stageId)` — установка стадии в памяти.

## Пример

Переведите элемент `$itemId` в стадию `$targetStageId` текущего направления.

```php
if (!$factory->isStagesEnabled())
{
    throw new \RuntimeException('Стадии для выбранного типа выключены');
}

$items = $factory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => $itemId],
    'limit' => 1,
], $userId);
$item = $items[0] ?? null;
if ($item === null)
{
    throw new \RuntimeException('Элемент не найден или недоступен');
}

$categoryId = $factory->isCategoriesSupported() ? $item->getCategoryId() : null;
if ($factory->getStageFromCategory($categoryId, $targetStageId) === null)
{
    throw new \RuntimeException('Стадия не принадлежит направлению элемента');
}

if (!$permissions->item()->canUpdateItem($item))
{
    throw new \RuntimeException('Нет права изменить элемент');
}

$sourceStageId = $item->getStageId();
if ($sourceStageId !== $targetStageId)
{
    $identifier = \Bitrix\Crm\ItemIdentifier::createByItem($item);
    if (!$permissions->item()->canChangeStage($identifier, $sourceStageId, $targetStageId))
    {
        throw new \RuntimeException('Переход в выбранную стадию запрещен');
    }

    $item->setStageId($targetStageId);
    $context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
    $result = $factory->getUpdateOperation($item, $context)->launch();
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Для списка допустимых переходов переберите стадии текущего направления и примените `canChangeStage()` к каждой целевой стадии. Не считайте следующую по `SORT` стадию автоматически разрешенной.

## Антипаттерны

### ❌ Прямая запись `STAGE_ID` через ORM
**Почему плохо:** такая запись не обновляет историю, не запускает автоматизацию и бизнес-процессы и может оставить несогласованные поля.
**Как надо:** выполнять переход через `setStageId()` и операцию фабрики.

### ❌ Проверка только права изменить элемент
**Почему плохо:** право изменить карточку не означает разрешения на конкретный переход, и операция завершится отказом.
**Как надо:** дополнительно проверять `canChangeStage()`.

### ❌ Доверие к `isSuccess()` без повторного чтения
**Почему плохо:** обработчик стадии может восстановить прежнее значение, а роботы выполняются отдельно.
**Как надо:** перечитывать элемент и сравнивать фактический `STAGE_ID`.

## Чек-лист

- [ ] Стадия проверена на принадлежность направлению через `getStageFromCategory()`?
- [ ] Право изменения элемента проверено через `canUpdateItem()`?
- [ ] Право перехода проверено через `canChangeStage()` с `ItemIdentifier`?
- [ ] Поля из `getRequiredFields()` заполнены до `launch()`?
- [ ] После операции элемент перечитан и `STAGE_ID` сверен?

## Связанные разделы

- @docs/modules/crm/stages/read-stages.md — чтение стадий и семантика.
- @docs/modules/crm/stages/change-category.md — перенос между направлениями.
- @docs/modules/crm/items/convert-lead.md — конвертация лида вместо смены статуса.
