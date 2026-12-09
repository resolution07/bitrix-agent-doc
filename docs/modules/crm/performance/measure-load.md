---
title: "Измерение нагрузки CRM"
description: "SqlTracker через startTracker и stopTracker, замер времени участка, метрики выборки и сравнение первого и последующих запусков."
ai_summary: "Connection::startTracker(true) собирает SQL-запросы, stopTracker останавливает сбор. SqlTracker возвращает число запросов и суммарное время. Замер выполняют в отдельном запросе без другого трекера."
tags: [bitrix, crm, performance, sqltracker, metrics]
---

# Измерение нагрузки CRM

## Описание

Время работы PHP-кода CRM складывается из чтения данных, проверок и связанных действий при сохранении. Фабрика выбирает элементы, а операция проверяет и сохраняет их, обновляет связанные данные и запускает автоматизацию. Чтобы найти причину задержки, измеряйте эти участки отдельно.

Сначала воспроизведите проблему для одного типа элемента, одного пользователя и фиксированного набора данных. Запишите фильтр, состав полей, размер порции и ожидаемый результат. Сравнение разных пользователей или направлений не покажет эффект изменения кода — выборки и проверки доступа могут различаться.

Метод `Connection::startTracker(true)` включает сбор SQL-запросов на выбранном соединении и очищает предыдущую статистику. Метод `stopTracker()` останавливает сбор. Объект `Bitrix\Diag\SqlTracker` возвращает число запросов через `getCounter()` и их суммарное время в секундах через `getTime()`.

Запускайте замер в отдельном диагностическом запросе без другого активного SQL-трекера. Время участка измеряйте отдельно от времени SQL: разница включает работу PHP и другие действия внутри участка.

## Границы

- Покрывает: `startTracker(true)`, `stopTracker()`, `getCounter()`, `getTime()`, `getQueries()` и замер участка через `microtime(true)`.
- Не покрывает: оптимизацию выборок и разбор кодов ошибок операций.
- Смежное — `@docs/modules/crm/performance/optimize-reads.md`: оптимизация чтения; `@docs/modules/crm/performance/diagnose-errors.md`: ошибки.

## Параметры

- `startTracker(true)` — начать сбор и очистить статистику;
- `stopTracker()` — остановить сбор;
- `getCounter()` — число запросов;
- `getTime()` — суммарное время SQL;
- `microtime(true)` — длительность участка;
- `getQueries()` — отдельные запросы для разбора.

## Пример

Прочитайте до 100 сделок, доступных пользователю `$userId`, и соберите показатели выборки. Фабрика создается до начала замера.

```php
if (!\Bitrix\Main\Loader::includeModule('crm'))
{
    throw new \RuntimeException('Не удалось подключить модуль CRM');
}
if ($userId <= 0)
{
    throw new \RuntimeException('Укажите ID пользователя');
}

$factory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Deal);
if ($factory === null)
{
    throw new \RuntimeException('Фабрика сделок недоступна');
}

$connection = \Bitrix\Main\Application::getConnection();
$tracker = $connection->startTracker(true);
$startedAt = microtime(true);

try
{
    $deals = $factory->getItemsFilteredByPermissions([
        'select' => ['ID', 'TITLE', 'COMPANY_ID'],
        'filter' => ['>ID' => 0],
        'order' => ['ID' => 'ASC'],
        'limit' => 100,
    ], $userId);
}
finally
{
    $elapsedSeconds = microtime(true) - $startedAt;
    $connection->stopTracker();
}

$metrics = [
    'items' => count($deals),
    'elapsedSeconds' => $elapsedSeconds,
    'sqlQueries' => $tracker->getCounter(),
    'sqlSeconds' => $tracker->getTime(),
];
```

## Антипаттерны

### ❌ Замер без остановки трекера при исключении
**Почему плохо:** сбор остается включенным и влияет на последующие операции, а метрики не формируются.
**Как надо:** останавливать трекер в блоке `finally`.

### ❌ Трактовка времени SQL как полного времени участка
**Почему плохо:** разница включает работу PHP, обработчики и связанные действия, поэтому причина задержки будет определена неверно.
**Как надо:** сравнивать время участка и время SQL отдельно.

### ❌ Публикация текстов запросов в общий журнал
**Почему плохо:** `getQueries()` может содержать данные клиентов.
**Как надо:** хранить подробную диагностику в закрытом журнале.

## Чек-лист

- [ ] Замер выполнен для одного типа, одного пользователя и фиксированного набора данных?
- [ ] Трекер останавливается в блоке `finally`?
- [ ] Время участка и время SQL сравниваются отдельно?
- [ ] Фабрика создана до начала замера?
- [ ] Тексты запросов не попали в общий журнал?

## Связанные разделы

- @docs/modules/crm/performance/optimize-reads.md — оптимизация чтения.
- @docs/modules/crm/performance/diagnose-errors.md — диагностика ошибок.
- @docs/modules/crm/architecture/operation-lifecycle.md — стоимость сохранения.
