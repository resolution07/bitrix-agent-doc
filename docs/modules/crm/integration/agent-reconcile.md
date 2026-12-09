---
title: "Агент обмена и сверка расхождений"
description: "Запуск импорта и экспорта агентом, блокировка на десять минут, учет удалений через очередь и findDealMismatches для поиска missing и key-mismatch."
ai_summary: "Агент выполняет импорт и экспорт в одном запуске и всегда возвращает строку своего вызова. Удаления передают через очередь, потому что после удаления поля недоступны. Сверка находит пропущенные и ошибочно связанные записи."
tags: [bitrix, crm, integration, agent, reconcile]
---

# Агент обмена и сверка расхождений

## Описание

Агент выполняет импорт и экспорт в одном запуске. На время запуска система блокирует агента на десять минут. Если запуск длится дольше, блокировка истекает, и тот же агент может запуститься параллельно. Держите порцию небольшой, чтобы запуск укладывался в десять минут, и не вызывайте функции обмена из другого места.

Функция агента запускает импорт, отправляет отчет, сохраняет номер изменения и выполняет экспорт стадий. Она всегда возвращает строку своего вызова, поэтому агент запустится снова по расписанию, а ошибка одного запуска не остановит агента. Если отчет не отправлен, номер изменения остается прежним, и следующий запуск повторит те же изменения.

Выборка по `MOVED_TIME` не находит сделки, которых больше нет в CRM. После удаления CRM отправляет событие `OnAfterCrmDealDelete` с ID сделки, но прочитать ее поля, включая `ORIGIN_ID`, уже нельзя. Поэтому учетная система хранит ID сделки из отчета импорта и по нему определяет заказ. Передавайте удаление из обработчика события в собственную очередь заданий, а не обращайтесь к учетной системе синхронно.

Функция `findDealMismatches()` находит то, что обмен пропустил: удаленные сделки и ошибочно связанные ключи. Запускайте ее отдельным агентом, например раз в сутки.

## Границы

- Покрывает: `runExchangeAgent()`, десятиминутную блокировку агента, учет удалений через очередь, `findDealMismatches()`.
- Не покрывает: контракт обмена и настройки, импорт записей и отчет.
- Смежное — `@docs/modules/crm/integration/export-stages.md`: экспорт стадий; `@docs/modules/crm/integration/import-report-retry.md`: отчет и повтор.

## Параметры

- `runExchangeAgent()` — импорт, отчет и экспорт;
- `CAgent::AddAgent($function, $module, 'N', 300)` — регистрация;
- `findDealMismatches($erpDeals)` — расхождения;
- `missing` — сделки нет в CRM;
- `key-mismatch` — другой ключ или ключ другой системы.

## Пример

```php
function runExchangeAgent(): string
{
    $agent = '\\Example\\ErpSync\\runExchangeAgent();';
    if (!Loader::includeModule('crm'))
    {
        return $agent;
    }

    try
    {
        $context = createContext();

        $afterSequence = (int)Option::get(MODULE_ID, 'erp_import_sequence', 0);
        $import = runImport(fetchErpChanges($afterSequence, 50), $afterSequence, $context);
        if ($import['report'] !== [])
        {
            sendErpReport($import['report']);
        }

        if ($import['lastSequence'] > $afterSequence)
        {
            Option::set(MODULE_ID, 'erp_import_sequence', (string)$import['lastSequence']);
        }

        exportDealStages($context, static fn(array $stages): bool => sendErpStages($stages));
    }
    catch (\Throwable $exception)
    {
        error_log('ERP exchange failed: ' . $exception->getMessage());
    }

    return $agent;
}
```

Сверка возвращает расхождения по ID заказа:

```php
function findDealMismatches(array $erpDeals): array
{
    if ($erpDeals === [])
    {
        return [];
    }

    $deals = getFactory(CCrmOwnerType::Deal)->getItems([
        'select' => [
            Item::FIELD_NAME_ID,
            Item::FIELD_NAME_ORIGINATOR_ID,
            Item::FIELD_NAME_ORIGIN_ID,
        ],
        'filter' => ['@ID' => array_values($erpDeals)],
    ]);

    $originByDealId = [];
    foreach ($deals as $deal)
    {
        $isOwnDeal = (string)$deal->get(Item::FIELD_NAME_ORIGINATOR_ID) === ORIGINATOR;
        $originByDealId[$deal->getId()] = $isOwnDeal ? (string)$deal->get(Item::FIELD_NAME_ORIGIN_ID) : '';
    }

    $mismatches = [];
    foreach ($erpDeals as $orderId => $dealId)
    {
        if (!isset($originByDealId[$dealId]))
        {
            $mismatches[$orderId] = 'missing';
        }
        elseif ($originByDealId[$dealId] !== (string)$orderId)
        {
            $mismatches[$orderId] = 'key-mismatch';
        }
    }

    return $mismatches;
}
```

## Антипаттерны

### ❌ Синхронное обращение к учетной системе из обработчика удаления
**Почему плохо:** обработчик выполняется синхронно с сохранением, а недоступность внешнего сервиса задерживает запрос CRM.
**Как надо:** передавать удаление в собственную очередь заданий.

### ❌ Ручной запуск `runImport()` при работающем агенте
**Почему плохо:** два процесса могут одновременно не найти запись и создать по одной, что даст дубль.
**Как надо:** запускать обмен только из агента.

### ❌ Автоматическое исправление расхождений тем же кодом обмена
**Почему плохо:** причина расхождения неизвестна, и автоматическая правка может создать новые несоответствия.
**Как надо:** разбирать расхождения вручную по результатам сверки.

## Чек-лист

- [ ] Агент возвращает строку своего вызова при любом исходе?
- [ ] Порция укладывается в десятиминутную блокировку?
- [ ] Удаления передаются в очередь, а не обрабатываются синхронно?
- [ ] Обмен запускается только из агента?
- [ ] Расхождения разбираются вручную, без автоправки тем же кодом?

## Связанные разделы

- @docs/modules/crm/integration/export-stages.md — экспорт стадий.
- @docs/modules/crm/integration/import-report-retry.md — отчет и повтор.
- @docs/modules/crm/events/prevent-duplicates.md — защита от повторов.
