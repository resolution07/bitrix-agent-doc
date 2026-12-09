---
title: "Поиск и завершение дел"
description: "CCrmActivity::GetList по основному элементу и BINDINGS, фильтр COMPLETED и CHECK_PERMISSIONS, завершение через Update и проверка результата."
ai_summary: "GetList выбирает дела по типу и ID основного элемента или по привязке BINDINGS. Для поиска по любой привязке передают пару типа и ID в фильтр. Завершают дело по его ID через Update и подтверждают повторным чтением."
tags: [bitrix, crm, activities, getlist, complete]
---

# Поиск и завершение дел

## Описание

Метод `CCrmActivity::GetList()` выбирает дела по типу и ID основного элемента, а также по состоянию `COMPLETED`. Передавайте оба поля владельца, иначе одинаковые числовые ID разных типов смешаются в выборке. Фильтр `CHECK_PERMISSIONS => 'Y'` сохраняет проверку прав.

В примерах `GetList()` получает пять аргументов: порядок сортировки, фильтр, группировку, параметры постраничной выборки и список возвращаемых полей. Значение `false` на третьем и четвертом месте означает, что группировка и постраничная выборка не нужны.

Для поиска по любой привязке передайте пару типа и ID в фильтре `BINDINGS`. Такой запрос найдет дела выбранного контакта, включая те, у которых основным элементом указана сделка. Поля `OWNER_TYPE_ID` и `OWNER_ID` в найденной строке по-прежнему показывают основной элемент дела.

Завершайте дело по его ID, а не по ID сделки. Сначала получите запись с учетом прав, проверьте привязку и состояние. Это защищает от завершения чужого дела и от повторного изменения уже выполненного. Метод `CCrmActivity::Update()` принимает ID дела и изменяемые поля, по умолчанию проверяет права и регистрирует событие.

## Границы

- Покрывает: `CCrmActivity::GetList()`, фильтры `OWNER_TYPE_ID`, `OWNER_ID`, `COMPLETED`, `BINDINGS`, завершение через `Update()`.
- Не покрывает: создание и привязку дела, отличие дела от истории изменений.
- Смежное — `@docs/modules/crm/activities/create-activity.md`: создание дела; `@docs/modules/crm/integration/match-records.md`: соответствие внешних ключей.

## Как выбрать

- Если нужны дела по основному элементу — фильтр по `OWNER_TYPE_ID` и `OWNER_ID`.
- Если нужны дела по любой привязке — фильтр `BINDINGS` с парой типа и ID.

## Параметры

- `GetList($order, $filter, false, false, $select)` — выборка дел;
- `OWNER_TYPE_ID`, `OWNER_ID` — основной элемент;
- `COMPLETED` — `'N'` для открытых, `'Y'` для завершенных;
- `BINDINGS` — фильтр по любой привязке;
- `Update($id, ['COMPLETED' => 'Y'])` — завершение.

## Пример

Получите открытые дела выбранной сделки по времени начала.

```php
$result = \CCrmActivity::GetList(
    ['START_TIME' => 'ASC'],
    [
        'OWNER_TYPE_ID' => \CCrmOwnerType::Deal,
        'OWNER_ID' => $dealId,
        'COMPLETED' => 'N',
        'CHECK_PERMISSIONS' => 'Y',
    ],
    false,
    false,
    ['ID', 'SUBJECT', 'START_TIME', 'RESPONSIBLE_ID', 'COMPLETED']
);

$openActivities = [];
while ($activity = $result->Fetch())
{
    $openActivities[] = $activity;
}
```

Завершите встречу, созданную ранее. При повторном запуске выполненное дело останется без изменений.

```php
$activity = \CCrmActivity::GetList(
    [],
    [
        '=ID' => (int)$activityId,
        'OWNER_TYPE_ID' => \CCrmOwnerType::Deal,
        'OWNER_ID' => $dealId,
        'CHECK_PERMISSIONS' => 'Y',
    ],
    false,
    false,
    ['ID', 'OWNER_TYPE_ID', 'OWNER_ID', 'COMPLETED']
)->Fetch();

if (!$activity)
{
    throw new \RuntimeException('Дело не найдено или недоступно');
}

if ($activity['COMPLETED'] !== 'Y')
{
    $updated = \CCrmActivity::Update((int)$activity['ID'], [
        'COMPLETED' => 'Y',
    ]);

    if (!$updated)
    {
        throw new \RuntimeException('Не удалось завершить дело');
    }
}
```

## Антипаттерны

### ❌ Фильтр только по `OWNER_ID`
**Почему плохо:** одинаковый числовой ID у сделки и контакта смешает дела разных типов.
**Как надо:** передавать и `OWNER_TYPE_ID`, и `OWNER_ID`.

### ❌ Завершение дела по ID сделки
**Почему плохо:** у сделки может быть несколько дел, и обновление затронет не то действие или не выполнится.
**Как надо:** получать ID дела и обновлять его отдельно.

### ❌ Повторное завершение уже выполненного дела
**Почему плохо:** лишний вызов `Update()` запускает события и связанные действия без изменения результата.
**Как надо:** проверять `COMPLETED` перед обновлением и подтверждать результат чтением.

## Чек-лист

- [ ] В фильтре переданы и `OWNER_TYPE_ID`, и `OWNER_ID`?
- [ ] Для поиска по любой привязке используется `BINDINGS`, а не `OWNER_ID`?
- [ ] Дело завершается по своему ID, а не по ID сделки?
- [ ] Перед `Update()` проверено, что `COMPLETED` не равен `Y`?
- [ ] Проверка прав `CHECK_PERMISSIONS` сохранена в выборке?

## Связанные разделы

- @docs/modules/crm/activities/create-activity.md — создание дела.
- @docs/modules/crm/activities/activity-vs-history.md — отличие от истории.
- @docs/modules/crm/integration/match-records.md — соответствие внешних ключей.
