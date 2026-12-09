---
title: "Архив заказов: запуск, чтение и восстановление"
description: "Практические сценарии архива: проверка на тестовом заказе, ограничение доступа, исключение заказов, поиск, чтение данных и удаление записи."
ai_summary: "Методы архива не проверяют права, поэтому запуск выполняют из служебного скрипта с проверкой авторизации и sessid. Заказ исключают через OnSaleOrderBeforeArchived. returnArchivedOrder восстанавливает объект только в памяти и не делает заказ активным."
tags: [bitrix, sale, archive, restore, permissions, orders]
---

# Архив заказов: запуск, чтение и восстановление

## Описание

Методы архива не проверяют права пользователя. Запускайте архивирование только из служебного скрипта с ограниченным доступом, а значения фильтра задавайте в коде — не передавайте их напрямую из внешнего запроса.

Если архивирование запускает PHP-страница сайта, сначала проверьте авторизацию, права администратора и токен сессии. Размещайте проверку после подключения пролога: он создает глобальный объект `$USER` и подключает `check_bitrix_sessid()`.

Чтобы найти заказ по обычному идентификатору, выполните два запроса по порядку: `Order::load($orderId)`, а если он вернул `null` — `Archive\Manager::getList()` с фильтром по `ORDER_ID`. Отсутствие активного заказа не доказывает архивирование: заказ мог быть удален, а идентификатор — указан неверно.

## Границы

- Покрывает: запуск `Archive\Manager::archiveOrders()` и `archiveByOptions()`, ограничение доступа, поиск по `ORDER_ID`, чтение `getById()` и `getBasketList()`, восстановление, удаление, события архива.
- Не покрывает: устройство архива и настройки автоархивирования, объединение архивных данных в отчетах.
- Устройство архива — `@docs/modules/sale/orders/archive.md`; отчеты по архиву — `@docs/modules/sale/orders/reports.md`.

## Как выбрать

- Заказ нужен только для истории — читайте архивный объект; нужен в работе — создавайте новый заказ через `Order::create()`.
- Нужно исключить заказ из архивирования — верните ошибку из `OnSaleOrderBeforeArchived`; отменить восстановление событием нельзя.

## Параметры

- `archiveOrders($filter, $limit, $timeExecution)` — принимает фильтр активных заказов, лимит и время выполнения; возвращает `Bitrix\Sale\Result` с ключом `count`.
- `getById($archiveId)` — поля заказа по `ID` строки архива.
- `getBasketList(['filter' => ['=ARCHIVE_ID' => $archiveId]])` — позиции корзины.
- `returnArchivedOrder($archiveId)` — объект `Bitrix\Sale\Archive\Order` или `null`; наследует `Bitrix\Sale\Order`.
- `delete($archiveId)` — удаляет строку заказа, упакованные данные и строки архивной корзины.
- `OnSaleOrderBeforeArchived` — событие перед записью архива, параметр `ENTITY` содержит активный заказ.
- `OnSaleArchiveOrderBeforeRestored` — событие внутри `returnArchivedOrder()`, параметр `ENTITY` содержит `Recovery\Restorer`.

## Пример

Ограничение доступа к запуску:

```php
global $USER;

if (!$USER instanceof \CUser || !$USER->IsAuthorized())
{
    throw new \RuntimeException('Требуется авторизация');
}

if (!$USER->IsAdmin())
{
    throw new \RuntimeException('Недостаточно прав');
}

if (!check_bitrix_sessid())
{
    throw new \RuntimeException('Сессия запроса недействительна');
}
```

Исключение заказов из архивирования:

```php
use Bitrix\Main\Event;
use Bitrix\Main\EventManager;
use Bitrix\Main\EventResult;
use Bitrix\Sale\Order;
use Bitrix\Sale\ResultError;

EventManager::getInstance()->addEventHandler(
    'sale',
    'OnSaleOrderBeforeArchived',
    static function (Event $event): ?EventResult
    {
        $order = $event->getParameter('ENTITY');

        if (!$order instanceof Order)
        {
            return null;
        }

        $protectedOrderIds = [123, 456];

        if (!in_array($order->getId(), $protectedOrderIds, true))
        {
            return null;
        }

        return new EventResult(
            EventResult::ERROR,
            new ResultError(
                'Заказ исключен из архивирования правилами проекта',
                'ORDER_ARCHIVING_BLOCKED'
            ),
            'sale'
        );
    }
);
```

Чтение данных архивного заказа:

```php
$archiveId = 789;
$archiveRow = \Bitrix\Sale\Archive\Manager::getById($archiveId)->fetch();

if (!$archiveRow)
{
    throw new \RuntimeException('Архивная запись не найдена');
}

$basketItems = \Bitrix\Sale\Archive\Manager::getBasketList([
    'select' => ['ID', 'PRODUCT_ID', 'NAME', 'PRICE', 'QUANTITY', 'CURRENCY'],
    'filter' => ['=ARCHIVE_ID' => $archiveId],
    'order' => ['ID' => 'ASC'],
])->fetchAll();

$archivedOrder = \Bitrix\Sale\Archive\Manager::returnArchivedOrder($archiveId);
```

Возврат в работу выполняется созданием нового заказа: получите архивный объект, создайте заказ через `Order::create()`, заново соберите корзину, сопоставьте свойства с актуальными определениями, создайте оплаты и отгрузки, сохраните и проверьте результат. Исходную строку архива удаляйте только после проверки нового заказа и резервной копии.

## Антипаттерны

### ❌ Использование архивного объекта как активного заказа
**Почему плохо:** `applyDiscount()` возвращает пустой результат, объект предназначен только для чтения, `save()` не вернет заказ в работу.
**Как надо:** создать новый активный заказ и перенести в него нужные данные.

### ❌ Проверка прав через событие `OnSaleArchiveOrderBeforeRestored`
**Почему плохо:** возвращаемое значение обработчика не отменяет восстановление, событие предназначено для действий перед сборкой объекта.
**Как надо:** проверять права до вызова `returnArchivedOrder()`.

### ❌ Удаление архивной записи для «освобождения места» перед отчетом
**Почему плохо:** после удаления запись восстанавливается только из резервной копии, отчет теряет историю.
**Как надо:** удалять только после истечения регламентного срока хранения.

## Чек-лист

- [ ] Проверка перед `archiveOrders()` выполняется после пролога и содержит авторизацию, `IsAdmin()` и `check_bitrix_sessid()`?
- [ ] Поиск заказа начинается с `Order::load()`, а архивная строка ищется по `=ORDER_ID`, а не по `ID`?
- [ ] Методам, ожидающим `$archiveId`, передается `ID` строки архива, а не `ORDER_ID`?
- [ ] Восстановление в работу выполняется созданием нового заказа, а не `save()` архивного объекта?
- [ ] Удаление архивной записи происходит только после истечения срока хранения и проверки резервной копии?

## Связанные разделы

- @docs/modules/sale/orders/archive.md — устройство архива и настройки.
- @docs/modules/sale/orders/reports.md — объединение активных и архивных данных.
- @docs/modules/sale/accounts/orders-and-profiles.md — история заказов покупателя.
