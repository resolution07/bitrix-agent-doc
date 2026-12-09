---
title: "Экспорт стадии сделки во внешнюю систему"
description: "Выбор источника изменений по MOVED_TIME, фильтр MOVED_BY, курсор экспорта из времени и ID, подтверждение приема и учет удалений."
ai_summary: "Экспорт отбирает сделки обмена, стадию которых изменили после курсора. MOVED_TIME и MOVED_BY подходят только для стадии. Курсор хранит время и ID последней принятой сделки, чтобы не пропустить изменения в одну секунду."
tags: [bitrix, crm, integration, export, movetime, cursor]
---

# Экспорт стадии сделки во внешнюю систему

## Описание

Обратное направление передает учетной системе стадию сделки. Код находит сделки обмена, стадию которых изменили после прошлого запуска, отправляет порцию и только после подтверждения сохраняет позицию экспорта.

Изменения можно получать из событий или из выборки по времени. Пример получает стадию выборкой по времени перемещения сделки.

| Источник | Что получает код | Ограничения |
|---|---|---|
| Поля `MOVED_TIME` и `MOVED_BY` | Время последней смены стадии и пользователя, который ее сменил | Подходят только для стадии. Время записано с точностью до секунды |
| Поле `UPDATED_TIME` | Время последнего изменения любого поля | Меняется и при записи импорта, поэтому требует дополнительной проверки собственных изменений |
| Событие `OnAfterCrmDealUpdate` | Массив полей при каждом изменении | Выполняется синхронно с сохранением. Пропущенное событие нельзя получить повторно без собственной очереди |

Операция записывает в `MOVED_TIME` текущее время, а в `MOVED_BY` — ID пользователя из контекста, только когда меняется поле `STAGE_ID`. Импорт стадию существующей сделки не меняет. Новую сделку импорт создает от имени пользователя обмена, и ее `MOVED_BY` равен ID этого пользователя. Фильтр по `MOVED_BY` исключает такие сделки из экспорта.

После отправки порции код запоминает, на какой сделке остановился. Курсор экспорта состоит из времени смены стадии `MOVED_TIME` и ID последней сделки, которую приняла учетная система. Проверка ID нужна, потому что несколько сделок могут сменить стадию в одну секунду.

## Границы

- Покрывает: выборку сделок по `MOVED_TIME` и `MOVED_BY`, курсор из времени и ID, подтверждение приема порции.
- Не покрывает: агент и сверку расхождений, событие изменения сделки целиком.
- Смежное — `@docs/modules/crm/integration/agent-reconcile.md`: агент и сверка; `@docs/modules/crm/events/after-save-events.md`: событие изменения.

## Как выбрать

- Если нужна только смена стадии — `MOVED_TIME` и `MOVED_BY`.
- Если нужны любые изменения — `UPDATED_TIME` с различением импорта или своя очередь.
- Если нужна реакция в момент изменения — событие `OnAfterCrmDealUpdate` с очередью.

## Параметры

- `erp_export_cursor` — JSON с ключами `time` и `id`;
- фильтр `!=MOVED_BY` — исключение собственных изменений;
- `order` по `MOVED_TIME` и `ID` — устойчивый порядок;
- `limit` — размер порции;
- `$send($stages)` — подтверждение приема.

## Пример

Функция `exportDealStages()` отбирает до 50 сделок обмена, передает их стадии в функцию `$send` и сохраняет курсор, если `$send` вернула `true`.

```php
function exportDealStages(Context $context, callable $send, int $limit = 50): int
{
    $factory = getFactory(CCrmOwnerType::Deal);
    $userId = $context->getUserId();

    $cursor = json_decode((string)Option::get(MODULE_ID, 'erp_export_cursor', ''), true);
    $cursorTime = DateTime::createFromTimestamp((int)($cursor['time'] ?? 0));
    $cursorId = (int)($cursor['id'] ?? 0);

    $deals = $factory->getItemsFilteredByPermissions([
        'select' => [
            Item::FIELD_NAME_ID,
            Item::FIELD_NAME_ORIGIN_ID,
            Item::FIELD_NAME_STAGE_ID,
            Item::FIELD_NAME_MOVED_TIME,
        ],
        'filter' => [
            '=' . Item::FIELD_NAME_ORIGINATOR_ID => ORIGINATOR,
            '!=' . Item::FIELD_NAME_MOVED_BY => $userId,
            [
                'LOGIC' => 'OR',
                ['>' . Item::FIELD_NAME_MOVED_TIME => $cursorTime],
                [
                    '=' . Item::FIELD_NAME_MOVED_TIME => $cursorTime,
                    '>' . Item::FIELD_NAME_ID => $cursorId,
                ],
            ],
        ],
        'order' => [
            Item::FIELD_NAME_MOVED_TIME => 'ASC',
            Item::FIELD_NAME_ID => 'ASC',
        ],
        'limit' => $limit,
    ], $userId);

    if ($deals === [])
    {
        return 0;
    }

    $stages = [];
    foreach ($deals as $deal)
    {
        $stages[] = [
            'orderId' => (string)$deal->get(Item::FIELD_NAME_ORIGIN_ID),
            'dealId' => $deal->getId(),
            'stageId' => (string)$deal->get(Item::FIELD_NAME_STAGE_ID),
        ];
    }

    if ($send($stages) !== true)
    {
        throw new \RuntimeException('Учетная система не подтвердила прием стадий');
    }

    $lastDeal = $deals[count($deals) - 1];
    Option::set(MODULE_ID, 'erp_export_cursor', json_encode([
        'time' => $lastDeal->get(Item::FIELD_NAME_MOVED_TIME)->getTimestamp(),
        'id' => $lastDeal->getId(),
    ]));

    return count($stages);
}
```

## Антипаттерны

### ❌ Курсор только по времени
**Почему плохо:** несколько сделок могут сменить стадию в одну секунду, и часть изменений будет пропущена.
**Как надо:** хранить время и ID и сравнивать пару значений.

### ❌ Сохранение курсора до подтверждения приема
**Почему плохо:** при сбое отправки неподтвержденные стадии больше не попадут в выборку.
**Как надо:** сохранять курсор только после `true` от учетной системы.

### ❌ Экспорт по `UPDATED_TIME` без различения импорта
**Почему плохо:** время меняется и при записи импорта, поэтому собственные изменения вернутся в учетную систему.
**Как надо:** использовать `MOVED_TIME` и фильтр по `MOVED_BY` либо отдельную очередь.

## Чек-лист

- [ ] Курсор хранит и время `MOVED_TIME`, и ID последней сделки?
- [ ] Курсор сохраняется только после подтверждения приема?
- [ ] Фильтр `!=MOVED_BY` исключает собственные изменения?
- [ ] Порядок задан по `MOVED_TIME` и `ID`?
- [ ] `UPDATED_TIME` не используется без различения импорта?

## Связанные разделы

- @docs/modules/crm/integration/agent-reconcile.md — агент, удаления и сверка.
- @docs/modules/crm/stages/read-stages.md — коды стадий направления.
- @docs/modules/crm/events/after-save-events.md — событие изменения.
