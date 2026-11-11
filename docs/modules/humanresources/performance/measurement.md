---
title: "Измерение эффекта оптимизации"
description: "Как измерить выборку humanresources через SqlTracker: количество и время запросов, память, состав результата и сравнение до и после."
ai_summary: "SqlTracker запускают перед вызовом и останавливают после результата. Сравнивают одинаковый сценарий: длительность, число запросов, память и идентификаторы результата. Оптимизация корректна, если нагрузка снизилась, а набор данных сохранился."
tags: [bitrix, humanresources, performance, sqltracker, measurement]
---

# Измерение эффекта оптимизации

## Описание

Сравнивайте одинаковый сценарий до и после изменения. Один замер без одинаковых входных данных не показывает влияние фильтра, пагинации или кеша.

Класс `Bitrix\Main\Diag\SqlTracker` измеряет количество и общее время SQL-запросов. Запускайте его непосредственно перед проверяемым вызовом и останавливайте после получения результата. Используйте трекер только в диагностическом сценарии с ограниченным доступом: собранные запросы и параметры могут содержать данные проекта.

Для каждого варианта фиксируйте входные идентификаторы, структуру, типы узлов и фильтры; число запросов и общее время; количество строк ORM и уникальных объектов; размер страницы и число обработанных страниц; состояние кеша и время жизни; объем памяти, если коллекция обрабатывается целиком.

Оптимизация считается корректной, если она уменьшила измеряемую нагрузку и сохранила ожидаемый набор идентификаторов, порядок и формат результата. После изменения фильтров отдельно проверьте пограничные случаи: пустой вход, последнюю неполную страницу, неактивный узел, команду вместо подразделения и структуру не по умолчанию.

## Параметры

- `$connection->startTracker(true)` — запуск трекера.
- `$tracker->getCounter()` — число запросов.
- `$tracker->getTime()` — общее время запросов.
- `$connection->stopTracker()` — остановка.
- `memory_get_usage(true)` — объем памяти.

## Пример

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\HumanResources\Type\NodeEntityType;
use Bitrix\Main\Application;
use Bitrix\Main\Loader;

// Подключить модуль
if (!Loader::includeModule('humanresources'))
{
    throw new \RuntimeException('Модуль humanresources недоступен');
}

// Подготовить измерение
$structureId = 2;
$connection = Application::getConnection();
$tracker = $connection->startTracker(true);
$startedAt = microtime(true);
$memoryBefore = memory_get_usage(true);

// Выполнить выборку
$nodes = Container::getNodeService()->findAll(
    structureId: $structureId,
    nodeTypes: [NodeEntityType::DEPARTMENT],
    limit: 50,
    offset: 0,
);

// Зафиксировать метрики
$duration = microtime(true) - $startedAt;
$memoryDelta = memory_get_usage(true) - $memoryBefore;
$queryCount = $tracker->getCounter();
$queryTime = $tracker->getTime();
$connection->stopTracker();

// Собрать идентификаторы результата
$resultIds = [];
foreach ($nodes as $node)
{
    $resultIds[] = $node->id;
}

// Сохранить показатели для сравнения
$measurement = [
    'duration' => $duration,
    'queryCount' => $queryCount,
    'queryTime' => $queryTime,
    'memoryDelta' => $memoryDelta,
    'resultCount' => count($resultIds),
    'resultIds' => $resultIds,
];
```

## Антипаттерны

### ❌ Сравнение замеров с разными входными данными
```php
// ПЛОХО: разное число получателей и фильтры
$before = measure(fn() => loadNodes($structureA, limit: 10));
$after = measure(fn() => loadNodes($structureB, limit: 100));
```
**Почему плохо:** разница отражает входные данные, а не эффект оптимизации.
**Как надо:** повторять тот же сценарий с теми же фильтрами, структурой и числом получателей.

### ❌ Оценка только по времени запроса
**Почему плохо:** время включает кеш и случайные задержки; состав результата при этом может измениться.
**Как надо:** сравнивать и метрики, и массив идентификаторов результата.

### ❌ Трекер на рабочей странице
**Почему плохо:** собранные SQL-запросы и параметры могут содержать чувствительные данные проекта.
**Как надо:** запускать трекер в диагностическом сценарии с ограниченным доступом и удалять временный код.

## Связанные разделы

- @docs/modules/humanresources/performance/optimization.md — что оптимизировать.
- @docs/modules/humanresources/performance/diagnostics.md — диагностика результата.
