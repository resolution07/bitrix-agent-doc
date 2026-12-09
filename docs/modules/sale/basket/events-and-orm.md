---
title: "События корзины и чтение через BasketTable"
description: "События сохранения, пересчета и удаления корзины, обработчик с ошибкой и ORM-выборка текущих позиций."
ai_summary: "События корзины подключают правила к готовым операциям: BeforeSaved, Saved, ItemRefreshData, ItemDeleted. Обработчик может вернуть EventResult::ERROR, и save() или refresh() вернет ошибку. BasketTable подходит только для чтения."
tags: [bitrix, sale, basket, events, orm, baskettable, handler]
---

# События корзины и чтение через BasketTable

## Описание

События модуля `sale` подключают бизнес-правила к уже готовым операциям корзины. Через обработчики можно проверить позицию перед сохранением, записать лог после изменения, отреагировать на удаление строки или изменить данные после пересчета провайдером.

Обработчики событий сохранения и пересчета могут вернуть ошибочный `\Bitrix\Main\EventResult`. В таком случае `save()` или `refresh()` вернет ошибку в объекте результата. Всегда проверяйте `isSuccess()` после этих методов.

## Границы

- Покрывает: события `OnSaleBasket*`, `EventResult::ERROR`, чтение текущих позиций через `BasketTable`.
- Не покрывает: жизненный цикл корзины и поля таблицы.
- Жизненный цикл — `@docs/modules/sale/basket/overview.md`; поля — `@docs/modules/sale/reference/basket-fields.md`.

## Как выбрать

- Нужно прочитать текущие корзины и позиции — `BasketTable::getList()`.
- Нужно изменить корзину — `Basket` и `BasketItem`.

## Параметры

| Событие | Когда срабатывает | Что передает |
|---|---|---|
| `OnSaleBasketBeforeSaved` | Перед сохранением корзины без заказа | Объект корзины в `ENTITY` |
| `OnSaleBasketSaved` | После сохранения корзины без заказа | Объект корзины в `ENTITY` |
| `OnSaleBasketItemBeforeSaved` | Перед сохранением позиции | Позицию в `ENTITY`, `IS_NEW`, старые значения в `VALUES` |
| `OnSaleBasketItemSaved` | После сохранения позиции | Позицию в `ENTITY`, `IS_NEW`, старые значения |
| `OnSaleBasketItemEntitySaved` | После сохранения позиции как объекта системы заказов | Позицию и старые значения полей |
| `OnSaleBasketItemRefreshData` | Во время пересчета каждой позиции | Позицию и данные от провайдера |
| `OnBeforeSaleBasketItemEntityDeleted` | Перед удалением позиции | Позицию и старые значения |
| `OnSaleBasketItemDeleted` | После удаления позиции при сохранении корзины | Массив значений удаленной позиции |

`BasketTable` хранит текущие корзины и позиции заказов. У текущей корзины поле `ORDER_ID` пустое, у позиции заказа — идентификатор заказа.

## Пример

Обработчик останавливает сохранение позиции с количеством больше десяти:

```php
\Bitrix\Main\EventManager::getInstance()->addEventHandler(
    'sale',
    'OnSaleBasketItemBeforeSaved',
    static function (\Bitrix\Main\Event $event): \Bitrix\Main\EventResult
    {
        /** @var \Bitrix\Sale\BasketItem $basketItem */
        $basketItem = $event->getParameter('ENTITY');

        if ($basketItem->getQuantity() > 10)
        {
            return new \Bitrix\Main\EventResult(
                \Bitrix\Main\EventResult::ERROR,
                new \Bitrix\Sale\ResultError(
                    'Количество позиции не должно быть больше 10',
                    'BASKET_ITEM_QUANTITY_LIMIT'
                ),
                'sale'
            );
        }

        return new \Bitrix\Main\EventResult(\Bitrix\Main\EventResult::SUCCESS);
    }
);
```

Чтение текущих позиций:

```php
$rows = \Bitrix\Sale\Internals\BasketTable::getList([
    'select' => ['ID', 'FUSER_ID', 'ORDER_ID', 'LID', 'PRODUCT_ID', 'NAME', 'QUANTITY', 'PRICE'],
    'filter' => [
        '=FUSER_ID' => \Bitrix\Sale\Fuser::getId(),
        '=LID' => $siteId,
        'ORDER_ID' => null,
    ],
    'order' => ['ID' => 'ASC'],
])->fetchAll();
```

## Антипаттерны

### ❌ Игнорирование `Result` после `save()` и `refresh()`
**Почему плохо:** обработчик события может вернуть ошибку, и данные останутся несохраненными.
**Как надо:** проверять `isSuccess()` и обрабатывать сообщения ошибок.

### ❌ Изменение корзины через `BasketTable::update()`
**Почему плохо:** обходятся события, проверки и согласование позиции с заказом.
**Как надо:** использовать `Basket` и `BasketItem`, а ORM — для чтения и отчетов.

## Чек-лист

- [ ] После `save()` и `refresh()` проверяется `isSuccess()`?
- [ ] Обработчик возвращает `EventResult::ERROR` при нарушении правила?
- [ ] Для чтения используется `BasketTable`, для записи — объекты?
- [ ] Текущая корзина фильтруется по пустому `ORDER_ID`?
- [ ] События подключаются через `EventManager`?

## Связанные разделы

- @docs/modules/sale/basket/overview.md — жизненный цикл корзины.
- @docs/modules/sale/reference/basket-fields.md — поля `BasketTable`.
- @docs/modules/sale/orders/events.md — события заказа.
