---
title: "Стадии направления и их семантика"
description: "getStages и getStageFromCategory, canReadInStage, семантика PROCESS, SUCCESS, FAILURE и выбор успешной стадии через getSuccessfulStage."
ai_summary: "getStages($categoryId) возвращает коллекцию стадий, упорядоченную по SORT. Семантика определяет результат процесса: P, S или F. Проверка по названию или позиции в списке ненадежна."
tags: [bitrix, crm, stages, semantics, phasessemantics]
---

# Стадии направления и их семантика

## Описание

Метод `getStages($categoryId)` возвращает коллекцию `Bitrix\Crm\EO_Status_Collection`. Стадии упорядочены по полю `SORT`. Для типа без направлений вызовите `getStages()` без ID категории. Перед чтением убедитесь, что стадии включены.

Метод `stage()->canReadInStage($entityTypeId, $categoryId, $stageId)` возвращает `true`, если пользователь может читать элементы в стадии. Передайте тип CRM, ID категории и строковый код стадии. Для типа без категорий передавайте `$categoryId = null`.

Метод `getStage($stageId)` ищет стадию среди направлений типа. Для проверки принадлежности выбранному направлению используйте `getStageFromCategory($categoryId, $stageId)`. Метод возвращает объект стадии или `null`. Проверка по названию ненадежна: названия можно изменить, а стадии разных направлений могут называться одинаково.

Список стадий для чтения не является списком разрешенных переходов конкретного элемента. Право перехода зависит от исходной и целевой стадий, элемента и пользователя.

## Границы

- Покрывает: `getStages()`, `getStage()`, `getStageFromCategory()`, `canReadInStage()`, семантику `PhaseSemantics` и `getSuccessfulStage()`.
- Не покрывает: переход стадии и различие типа, направления и стадии.
- Смежное — `@docs/modules/crm/stages/change-stage.md`; `@docs/modules/crm/stages/type-category-stage.md`.

## Как выбрать

- Нужен результат процесса — берите семантику через `getStageSemantics()`, а не название.
- Нужна успешная стадия направления — `getSuccessfulStage($categoryId)`.
- Нужна причина неуспеха — отберите стадии с семантикой `FAILURE`.

## Параметры

| Константа | Значение | Смысл |
|---|---|---|
| `PhaseSemantics::PROCESS` | `P` | Элемент находится в работе |
| `PhaseSemantics::SUCCESS` | `S` | Процесс завершен успешно |
| `PhaseSemantics::FAILURE` | `F` | Процесс завершен неуспешно |

Метод `getStageSemantics($stageId)` возвращает семантику стадии или `null`, если стадия не найдена. Для найденной стадии без определенной семантики метод возвращает `PROCESS`. Поэтому для определения результата используйте семантику, а не название, позицию стадии в списке или фрагмент ее кода.

Метод `getSuccessfulStage($categoryId)` возвращает успешную стадию выбранного направления либо `null`. Если нужно выбрать одну из причин неуспеха, просмотрите `getStages($categoryId)` и отберите стадии с семантикой `FAILURE`.

## Пример

Получите стадии основного направления сделок с ID `0`, доступные пользователю для чтения.

```php
$categoryId = 0;
if (!$factory->isStagesEnabled())
{
    throw new \RuntimeException('Стадии для выбранного типа выключены');
}

if ($factory->isCategoriesSupported())
{
    $category = $factory->getCategory($categoryId);
    if (
        $category === null
        || !$factory->isCategoryAvailable($categoryId)
        || !$permissions->category()->canReadItems($category)
    )
    {
        throw new \RuntimeException('Направление не найдено или недоступно');
    }
}
else
{
    $categoryId = null;
}

$stages = $factory->getStages($categoryId);
$stageData = [];
foreach ($stages as $stage)
{
    $stageId = $stage->getStatusId();
    if (!$permissions->stage()->canReadInStage($entityTypeId, $categoryId, $stageId))
    {
        continue;
    }

    $stageData[] = [
        'stageId' => $stageId,
        'name' => $stage->getName(),
        'semantics' => $factory->getStageSemantics($stageId),
    ];
}
```

Код успешной стадии выбирают так:

```php
$successfulStage = $factory->getSuccessfulStage($categoryId);
if ($successfulStage === null)
{
    throw new \RuntimeException('Успешная стадия направления не найдена');
}

$targetStageId = $successfulStage->getStatusId();
```

## Антипаттерны

### ❌ Определение результата по названию стадии
**Почему плохо:** названия можно изменить, а стадии разных направлений могут называться одинаково.
**Как надо:** использовать `getStageSemantics()` и константы `PhaseSemantics`.

### ❌ Ручное изменение признака закрытия вместо `STAGE_ID`
**Почему плохо:** семантика и признаки элемента вычисляются из стадии, и прямая запись расходится с процессом CRM.
**Как надо:** выполнять обычный переход в стадию с нужной семантикой.

## Чек-лист

- [ ] Стадии читаются через `getStages($categoryId)` с явной категорией?
- [ ] Перед чтением проверено `isStagesEnabled()`?
- [ ] Результат определяется по `getStageSemantics()`, а не по названию или позиции?
- [ ] Успешная стадия берется из `getSuccessfulStage($categoryId)`?
- [ ] Для чтения в стадии проверено `canReadInStage()`?

## Связанные разделы

- @docs/modules/crm/stages/change-stage.md — переход внутри направления.
- @docs/modules/crm/stages/type-category-stage.md — тип, направление и стадия.
- @docs/modules/crm/stages/read-categories.md — чтение направлений.
