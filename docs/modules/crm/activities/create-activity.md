---
title: "Создание и привязка дела"
description: "CCrmActivity::Add: поля встречи, OWNER_TYPE_ID и OWNER_ID, массив BINDINGS, внешний ключ ORIGIN_ID и несколько привязок к сделке и контакту."
ai_summary: "Add() принимает поля дела и возвращает ID записи. Встреча задается типом, темой, ответственным и временем. BINDINGS задает привязки к элементам, второй аргумент включает проверку прав."
tags: [bitrix, crm, activities, meeting, bindings]
---

# Создание и привязка дела

## Описание

Дело хранится отдельно от сделки, поэтому его создают через `CCrmActivity`. Если нужно изменить поле самой сделки, используйте операцию ее фабрики.

Метод `CCrmActivity::Add()` принимает поля дела и возвращает ID созданной записи. Для встречи укажите тип `TYPE_ID`, тему `SUBJECT`, ответственного `RESPONSIBLE_ID`, время и признак `COMPLETED`.

Основной элемент задают полями `OWNER_TYPE_ID` и `OWNER_ID`. Массив `BINDINGS` задает привязки к элементам CRM. Если привязку к основному элементу не указать в массиве, метод добавит ее сам. Дополнительные привязки задают парами типа и ID элемента.

Второй аргумент `Add()` включает проверку прав. Регистрацией события в истории CRM управляет третий аргумент `regEvent`; по умолчанию он равен `true`. Регистрация события не добавляет произвольную запись в таймлайн.

Дело типа «письмо» или «звонок» фиксирует действие в CRM. Вызов `CCrmActivity::Add()` сам не отправляет сообщение и не начинает разговор: для этого нужны почта или телефония.

## Границы

- Покрывает: `CCrmActivity::Add()`, поля встречи, `OWNER_TYPE_ID` и `OWNER_ID`, массив `BINDINGS`, внешний ключ `ORIGIN_ID`.
- Не покрывает: поиск и завершение дел, отличие дела от истории изменений.
- Смежное — `@docs/modules/crm/activities/find-and-complete-activities.md`: поиск и завершение; `@docs/modules/crm/relations/manage-contacts.md`: связь контакта со сделкой.

## Параметры

- `TYPE_ID` — тип дела, например `\CCrmActivityType::Meeting`;
- `OWNER_TYPE_ID`, `OWNER_ID` — основной элемент;
- `BINDINGS` — массив пар `OWNER_TYPE_ID` и `OWNER_ID`;
- `SUBJECT`, `DESCRIPTION` — тема и описание;
- `RESPONSIBLE_ID` — ответственный;
- `START_TIME`, `END_TIME` — время в формате пользователя;
- `COMPLETED` — `'N'` или `'Y'`;
- `ORIGIN_ID` — внешний ключ.

## Пример

Запланируйте часовую встречу через 24 часа для выбранной сделки.

```php
if (!\Bitrix\Main\Loader::includeModule('crm'))
{
    throw new \RuntimeException('Не удалось подключить модуль CRM');
}

$dealId = (int)($dealId ?? 0);
$responsibleId = (int)($responsibleId ?? 0);
if ($dealId <= 0 || $responsibleId <= 0)
{
    throw new \RuntimeException('Укажите ID сделки и ответственного');
}

$userId = (int)$GLOBALS['USER']->GetID();
if ($userId <= 0)
{
    throw new \RuntimeException('Требуется авторизованный пользователь');
}

// Проверяем, что текущий пользователь может прочитать сделку
$dealFactory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Deal);
if ($dealFactory === null || $dealFactory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => $dealId],
    'select' => [\Bitrix\Crm\Item::FIELD_NAME_ID],
    'limit' => 1,
], $userId) === [])
{
    throw new \RuntimeException('Сделка не найдена или недоступна');
}

// Округляем время до минуты и планируем встречу на следующий день
$startTime = (int)(ceil(time() / 60) * 60) + 24 * 60 * 60;
$endTime = $startTime + 60 * 60;
$startTimeFormatted = \Bitrix\Main\Type\DateTime::createFromTimestamp($startTime)->toString();
$endTimeFormatted = \Bitrix\Main\Type\DateTime::createFromTimestamp($endTime)->toString();

// Создаем дело и привязываем его к сделке
$activityFields = [
    'TYPE_ID' => \CCrmActivityType::Meeting,
    'OWNER_TYPE_ID' => \CCrmOwnerType::Deal,
    'OWNER_ID' => $dealId,
    'BINDINGS' => [
        [
            'OWNER_TYPE_ID' => \CCrmOwnerType::Deal,
            'OWNER_ID' => $dealId,
        ],
    ],
    'SUBJECT' => 'Обсудить условия поставки',
    'DESCRIPTION' => 'Согласовать сроки и следующий шаг',
    'RESPONSIBLE_ID' => $responsibleId,
    'START_TIME' => $startTimeFormatted,
    'END_TIME' => $endTimeFormatted,
    'COMPLETED' => 'N',
];
$activityId = \CCrmActivity::Add($activityFields, true);

if ((int)$activityId <= 0)
{
    throw new \RuntimeException('Не удалось создать дело');
}
```

Чтобы связать встречу также с контактом, добавьте вторую пару в `BINDINGS` после проверки доступа к контакту. Основным элементом останется сделка.

Для внешней встречи сохраните ее идентификатор в `ORIGIN_ID` и ищите дело по этому ключу до создания.

## Антипаттерны

### ❌ Надежда, что `Add()` отправит письмо или совершит звонок
**Почему плохо:** метод только фиксирует действие в CRM, а сообщение не уходит и разговор не начинается.
**Как надо:** использовать почту или телефонию отдельно от записи дела.

### ❌ Создание внешней встречи без `ORIGIN_ID`
**Почему плохо:** повторная обработка того же события создаст дубль дела.
**Как надо:** сохранять внешний ключ и искать существующее дело по нему до создания.

### ❌ Привязка к контакту без проверки доступа
**Почему плохо:** привязка дела не заменяет связь контакта со сделкой, а недоступный контакт приведет к отказу.
**Как надо:** проверять контакт выборкой с учетом прав до добавления в `BINDINGS`.

## Чек-лист

- [ ] В полях дела указаны `TYPE_ID`, `OWNER_TYPE_ID` и `OWNER_ID`?
- [ ] Второй аргумент `Add()` включает проверку прав?
- [ ] Для внешней встречи сохранен `ORIGIN_ID` и проверено отсутствие дубля?
- [ ] Доступ к контакту из `BINDINGS` проверен до создания дела?
- [ ] Метод не используется в расчете на отправку письма или звонка?

## Связанные разделы

- @docs/modules/crm/activities/find-and-complete-activities.md — поиск и завершение.
- @docs/modules/crm/activities/activity-vs-history.md — отличие от истории.
- @docs/modules/crm/relations/manage-contacts.md — связь контакта со сделкой.
