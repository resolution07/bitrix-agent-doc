---
title: "Создание и обновление профиля покупателя"
description: "Поиск свойств с флагом USER_PROPS, сохранение через DoSaveUserProfile, проверка записанных значений и удаление профиля."
ai_summary: "Профиль сохраняют методом CSaleOrderUserProps::DoSaveUserProfile(), который проверяет владельца, выбирает свойства с USER_PROPS = Y и преобразует значения. Возвращенный идентификатор не гарантирует запись каждого значения — читайте getProfileValues() для сверки. Удаляют через Delete()."
tags: [bitrix, sale, buyers, profile, userprops, save]
---

# Создание и обновление профиля покупателя

## Описание

Для создания и обновления профиля сначала сопоставьте коды свойств с их идентификаторами. Затем передайте значения методу классического ядра, который учитывает типы свойств профиля.

В профиль можно сохранять активные свойства выбранного типа плательщика с флагом `USER_PROPS = 'Y'`. Получите их через `OrderPropsTable` и сопоставьте по символьному коду. Конкретные коды задает проект.

Метод `CSaleOrderUserProps::DoSaveUserProfile()` проверяет владельца и тип плательщика существующего профиля, выбирает активные свойства с флагом `USER_PROPS = 'Y'`, преобразует значения списков, файлов и множественных свойств, создает недостающие строки и обновляет существующие. Чтобы создать профиль, передайте `0` вместо `$profileId`.

## Границы

- Покрывает: свойства с `USER_PROPS = 'Y'`, `DoSaveUserProfile()`, сверку `getProfileValues()` и удаление через `Delete()`.
- Не покрывает: чтение профилей и подстановку в заказ, пересчет статистики.
- Чтение — `@docs/modules/sale/accounts/orders-and-profiles.md`; статистика — `@docs/modules/sale/accounts/statistics.md`.

## Как выбрать

- Нужно создать профиль — передать `0` вместо `$profileId`.
- Нужно обновить профиль — передать существующий `$profileId`.

## Параметры

- `OrderPropsTable::getList()` с `'=USER_PROPS' => 'Y'` — свойства, доступные для профиля.
- `DoSaveUserProfile($userId, $profileId, $name, $personTypeId, $profileData, &$errors)` — сохранить профиль.
- `OrderUserProperties::getProfileValues($profileId)` — прочитать сохраненные значения.
- `OrderUserProperties::checkCorrect()` — проверить владельца перед удалением.
- `CSaleOrderUserProps::Delete($profileId)` — удалить профиль со значениями.
- `UserPropsTable::delete()` — не использовать для этого сценария.

## Пример

Поиск свойств для профиля:

```php
use Bitrix\Sale\Internals\OrderPropsTable;

$properties = OrderPropsTable::getList([
    'select' => ['ID', 'CODE', 'NAME', 'TYPE', 'MULTIPLE'],
    'filter' => [
        '=PERSON_TYPE_ID' => $personTypeId,
        '=ACTIVE' => 'Y',
        '=USER_PROPS' => 'Y',
    ],
    'order' => ['SORT' => 'ASC', 'ID' => 'ASC'],
]);

$profilePropertyIds = [];

while ($property = $properties->fetch())
{
    if ($property['CODE'] !== '')
    {
        $profilePropertyIds[$property['CODE']] = (int)$property['ID'];
    }
}
```

Сохранение:

```php
$errors = [];

$savedProfileId = \CSaleOrderUserProps::DoSaveUserProfile(
    $userId,
    $profileId,
    'Основной адрес',
    $personTypeId,
    $profileData,
    $errors
);

if ($savedProfileId === false)
{
    $messages = array_column($errors, 'TEXT');

    throw new \RuntimeException(
        $messages
            ? implode('; ', $messages)
            : 'Не удалось сохранить профиль'
    );
}
```

Массив `$profileData` содержит идентификаторы свойств заказа в ключах. Если массив значений пуст, метод вернет переданный идентификатор без ошибки.

Возвращенный идентификатор подтверждает создание или наличие заголовка профиля, но не гарантирует запись каждого значения: `DoSaveUserProfile()` не проверяет результаты всех внутренних операций. Для обязательных значений после сохранения вызовите `getProfileValues()` и сравните результат с ожидаемым.

Обновление профиля перед созданием заказа: сохраните профиль, заново получите значения и перенесите их в новый заказ — такой порядок исключает расхождение между профилем и заказом.

Удаление:

```php
use Bitrix\Sale\OrderUserProperties;

if (!OrderUserProperties::checkCorrect($profileId, $personTypeId, $userId))
{
    throw new \RuntimeException('Профиль не найден');
}

if (!\CSaleOrderUserProps::Delete($profileId))
{
    throw new \RuntimeException('Не удалось удалить профиль');
}
```

Удаление профиля не меняет свойства уже сохраненных заказов.

## Антипаттерны

### ❌ Запись `VALUE` профиля напрямую через ORM
**Почему плохо:** не выполняются преобразования местоположений, файлов, списков и множественных свойств.
**Как надо:** `CSaleOrderUserProps::DoSaveUserProfile()`.

### ❌ Использование `UserPropsTable::delete()` для удаления профиля
**Почему плохо:** в таблице нет каскадного удаления значений профиля, останутся «осиротевшие» строки.
**Как надо:** `CSaleOrderUserProps::Delete()` — он сначала удаляет значения, затем заголовок.

### ❌ Обновление профиля при каждом фоновом пересчете заказа
**Почему плохо:** параллельные оформления перезаписывают один профиль разными данными.
**Как надо:** сохранять профиль только по явному действию пользователя или правилу проекта.

### ❌ Ожидание появления покупателя в административном списке после создания профиля
**Почему плохо:** список *Магазин > Покупатели* строится по записям `BuyerStatistic`, а не по профилям.
**Как надо:** пересчитывать статистику покупателя отдельной служебной задачей.

## Исключения и legacy

- `UserPropsTable::delete()` для профиля не используют: нет каскадного удаления значений, остаются осиротевшие строки. Удаление — `CSaleOrderUserProps::Delete()`.

## Чек-лист

- [ ] Свойства отобраны по `ACTIVE`, `USER_PROPS` и типу плательщика?
- [ ] Сохранение идет через `DoSaveUserProfile()`, а не прямой записью `VALUE`?
- [ ] После сохранения значения сверены через `getProfileValues()`?
- [ ] Удаление выполняется через `Delete()` после `checkCorrect()`?
- [ ] `UserPropsTable::delete()` не используется для профиля?

## Связанные разделы

- @docs/modules/sale/accounts/orders-and-profiles.md — чтение профилей и подстановка в заказ.
- @docs/modules/sale/accounts/statistics.md — пересчет статистики покупателя.
- @docs/modules/sale/properties/settings.md — настройки свойств и флаг `USER_PROPS`.
