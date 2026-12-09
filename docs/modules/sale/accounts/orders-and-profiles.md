---
title: "Заказы и профили покупателя"
description: "Получение заказов и профилей по USER_ID, проверка владельца профиля, чтение значений профиля и подстановка в новый заказ."
ai_summary: "Order::getList() читает активные заказы, архивные записи нужно запрашивать отдельно. Профили фильтруют по USER_ID и PERSON_TYPE_ID, владельца проверяют через OrderUserProperties::checkCorrect(). Значения профиля переносят в коллекцию свойств нового заказа."
tags: [bitrix, sale, buyers, profile, orders, userprops]
---

# Заказы и профили покупателя

## Описание

Заказы хранят историю покупок, а профили — сохраненные контактные и адресные данные для новых оформлений. Получайте эти данные отдельными запросами по одному `USER_ID`.

Метод `Order::getList()` читает сохраненные заказы: фильтр `=USER_ID` выбирает заказы пользователя, `=LID` ограничивает результат сайтом. Не возвращает архивные заказы — если история должна включать архив, добавьте отдельный запрос к архиву.

Таблица `UserPropsTable` хранит заголовки профилей без сохраненных значений. Фильтруйте список одновременно по пользователю и типу плательщика. Если известен `$profileId`, дополнительно проверьте его владельца и тип плательщика через `OrderUserProperties::checkCorrect()` — такая проверка нужна перед чтением, изменением и удалением профиля по идентификатору из запроса.

## Границы

- Покрывает: `Order::getList()` по `USER_ID`, профили через `UserPropsTable`, `checkCorrect()` и `getProfileValues()`.
- Не покрывает: создание и обновление профиля, статистику покупателя.
- Сохранение профиля — `@docs/modules/sale/accounts/profile-save.md`; архив — `@docs/modules/sale/orders/archive-manage.md`.

## Как выбрать

- Нужны только активные заказы — `Order::getList()` с фильтром по `USER_ID` и `LID`.
- История должна включать архив — дополнительный запрос к архиву.

## Параметры

- `Order::getList(['select', 'filter', 'order', 'limit', 'offset'])` — список заказов.
- `UserPropsTable::getList()` — профили: `ID`, `NAME`, `USER_ID`, `PERSON_TYPE_ID`, `DATE_UPDATE`, `XML_ID`, `VERSION_1C`.
- `OrderUserProperties::checkCorrect($profileId, $personTypeId, $userId)` — проверка владельца и типа.
- `OrderUserProperties::getProfileValues($profileId)` — значения профиля: `orderPropertyId => value`.
- `UserPropsValueTable::getList()` — строки значений с идентификаторами.

## Пример

```php
use Bitrix\Sale\Order;

$orders = Order::getList([
    'select' => [
        'ID',
        'ACCOUNT_NUMBER',
        'DATE_INSERT',
        'STATUS_ID',
        'PRICE',
        'CURRENCY',
        'PAYED',
    ],
    'filter' => [
        '=USER_ID' => $userId,
        '=LID' => $siteId,
    ],
    'order' => [
        'DATE_INSERT' => 'DESC',
        'ID' => 'DESC',
    ],
    'limit' => 50,
]);

$orderList = $orders->fetchAll();
```

Профили пользователя:

```php
use Bitrix\Sale\Internals\UserPropsTable;

$profiles = UserPropsTable::getList([
    'select' => [
        'ID',
        'NAME',
        'USER_ID',
        'PERSON_TYPE_ID',
        'DATE_UPDATE',
    ],
    'filter' => [
        '=USER_ID' => $userId,
        '=PERSON_TYPE_ID' => $personTypeId,
    ],
    'order' => [
        'DATE_UPDATE' => 'DESC',
        'ID' => 'DESC',
    ],
]);

$profileList = $profiles->fetchAll();
```

Проверка и чтение значений:

```php
use Bitrix\Sale\OrderUserProperties;

if (!OrderUserProperties::checkCorrect($profileId, $personTypeId, $userId))
{
    throw new \RuntimeException('Профиль не принадлежит пользователю и типу плательщика');
}

$profileValues = OrderUserProperties::getProfileValues($profileId);
```

Метод `getProfileValues()` учитывает тип свойства: преобразует сериализованные множественные значения в массивы и загружает сведения о файлах для свойств типа `FILE`.

Подстановка профиля в новый заказ: создайте заказ для того же пользователя, назначьте тип плательщика и перенесите значения в коллекцию свойств.

```php
$order = Order::create($siteId, $userId, $currency);

$personTypeResult = $order->setPersonTypeId($personTypeId);
if (!$personTypeResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $personTypeResult->getErrorMessages())
    );
}

$propertyCollection = $order->getPropertyCollection();

foreach ($profileValues as $orderPropertyId => $value)
{
    $propertyValue = $propertyCollection->getItemByOrderPropertyId(
        (int)$orderPropertyId
    );

    if ($propertyValue === null)
    {
        continue;
    }

    $setValueResult = $propertyValue->setValue($value);
    if (!$setValueResult->isSuccess())
    {
        throw new \RuntimeException(
            implode('; ', $setValueResult->getErrorMessages())
        );
    }
}
```

Пример создает заказ только в памяти. Для полноценного заказа добавьте корзину, оплаты и отгрузки и вызовите `Order::save()`.

## Антипаттерны

### ❌ Чтение профиля по `$profileId` без `checkCorrect()`
**Почему плохо:** можно раскрыть данные чужого профиля или профиля другого типа плательщика.
**Как надо:** проверять владельца и тип перед чтением, изменением и удалением.

### ❌ Ожидание архивных заказов в `Order::getList()`
**Почему плохо:** история покупателя окажется неполной, старые заказы не попадут в список.
**Как надо:** добавлять отдельный запрос к архиву по `ORDER_ID`.

### ❌ Привязка профиля к фиксированным идентификаторам свойств
**Почему плохо:** коды и типы свойств отличаются между проектами, связь окажется неверной.
**Как надо:** сопоставлять свойства по символьному коду и типу плательщика.

## Чек-лист

- [ ] Профиль читается только после `checkCorrect()`?
- [ ] Список профилей фильтруется по `USER_ID` и `PERSON_TYPE_ID`?
- [ ] Архивные заказы запрашиваются отдельно?
- [ ] Свойства сопоставляются по коду и типу плательщика, а не по фиксированным ID?
- [ ] Значения профиля переносятся в коллекцию свойств нового заказа?

## Связанные разделы

- @docs/modules/sale/accounts/profile-save.md — создание и обновление профиля.
- @docs/modules/sale/accounts/overview.md — данные покупателя.
- @docs/modules/sale/orders/archive-manage.md — поиск архивных заказов.
