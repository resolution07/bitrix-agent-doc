---
title: "Свойства позиции корзины"
description: "Добавление, чтение, изменение и удаление свойств позиции корзины через коллекцию BasketItem::getPropertyCollection и redefine."
ai_summary: "Свойства позиции хранят детали выбора: цвет, размер, имя получателя. Одно свойство добавляют через getPropertyCollection()->createItem(), весь набор заменяют через redefine(), служебные CATALOG.XML_ID и PRODUCT.XML_ID сохраняются."
tags: [bitrix, sale, basket, properties, basketitem, collection]
---

# Свойства позиции корзины

## Описание

Свойства позиции переносят в заказ детали выбора: цвет, размер, имя получателя, параметры услуги или комментарий к конкретной строке.

Чтобы добавить одно свойство без замены остальных, получите коллекцию через `BasketItem::getPropertyCollection()` и создайте элемент коллекции.

## Границы

- Покрывает: `getPropertyCollection()`, `createItem()`, `setFields()`, `redefine()`, чтение и удаление свойств позиции.
- Не покрывает: поиск позиций с набором свойств и корзину заказа.
- Поиск — `@docs/modules/sale/basket/delete-and-search.md`; корзина заказа — `@docs/modules/sale/orders/update/change-basket.md`.

## Как выбрать

- Нужно добавить или изменить одно свойство — `createItem()` или `setField()`.
- Нужно заменить весь набор — `redefine()`, он сохраняет служебные свойства.

## Параметры

- `NAME` — название свойства, которое увидит пользователь или менеджер заказа.
- `CODE` — символьный код для поиска свойства в коде.
- `VALUE` — значение свойства.
- `SORT` — сортировка свойства в списке.
- `redefine(array $properties)` — заменить весь набор свойств; удаляет свойства, которых нет в массиве, кроме служебных `CATALOG.XML_ID` и `PRODUCT.XML_ID`.
- `getItemById($id)` — получить свойство по идентификатору.

## Пример

Добавление свойства:

```php
$basketItem = $basket->getItemById($basketItemId);

if (!$basketItem)
{
    throw new \RuntimeException('Позиция корзины не найдена');
}

$propertyCollection = $basketItem->getPropertyCollection();

$propertyItem = $propertyCollection->createItem();
$propertyResult = $propertyItem->setFields([
    'NAME' => 'Размер',
    'CODE' => 'SIZE',
    'VALUE' => 'M',
    'SORT' => 100,
]);

if (!$propertyResult->isSuccess())
{
    throw new \RuntimeException(implode('; ', $propertyResult->getErrorMessages()));
}

$basket->save();
```

Замена набора свойств:

```php
$propertyCollection->redefine([
    [
        'NAME' => 'Размер',
        'CODE' => 'SIZE',
        'VALUE' => 'M',
        'SORT' => 100,
    ],
    [
        'NAME' => 'Комментарий',
        'CODE' => 'COMMENT',
        'VALUE' => 'Подарочная упаковка',
        'SORT' => 300,
    ],
]);

$basket->save();
```

Чтение и изменение:

```php
foreach ($propertyCollection as $propertyItem)
{
    echo $propertyItem->getField('CODE') . ': ' . $propertyItem->getField('VALUE') . "\n";
}

$propertyItem = $propertyCollection->getItemById($propertyId);

if ($propertyItem)
{
    $propertyItem->setField('VALUE', 'Новое значение');
}

$basket->save();
```

Удаление свойства:

```php
$propertyItem = $propertyCollection->getItemById($propertyId);

if ($propertyItem)
{
    $deleteResult = $propertyItem->delete();

    if (!$deleteResult->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $deleteResult->getErrorMessages()));
    }
}

$basket->save();
```

## Антипаттерны

### ❌ Замена свойств через удаление всех элементов вручную
**Почему плохо:** легко потерять служебные свойства `CATALOG.XML_ID` и `PRODUCT.XML_ID`, которые нужны для обмена и сопоставления товара.
**Как надо:** использовать `redefine()`: метод сохраняет служебные свойства.

### ❌ Поиск свойства позиции только по названию
**Почему плохо:** названия редактируются и повторяются у разных позиций.
**Как надо:** задавать `CODE` и использовать его для поиска в коде.

## Чек-лист

- [ ] Для одного свойства используется `createItem()`, а не `redefine()`?
- [ ] Свойство ищется по `CODE`, а не по названию?
- [ ] Служебные `CATALOG.XML_ID` и `PRODUCT.XML_ID` не потеряны?
- [ ] После изменения вызывается `save()` корзины?
- [ ] Результаты `setFields()` и `delete()` проверяются?

## Связанные разделы

- @docs/modules/sale/basket/overview.md — поля позиции корзины.
- @docs/modules/sale/basket/delete-and-search.md — поиск позиций с набором свойств.
- @docs/modules/sale/orders/update/change-basket.md — изменение корзины заказа.
