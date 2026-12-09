---
title: "Описание обработчика и шаблон оплаты"
description: "Файл .description.php с бизнес-значениями, порядок поиска шаблона платежной системы и пример шаблона без платежной логики."
ai_summary: "description.php возвращает массив data с CODES бизнес-значений и описание. Шаблон ищут в local templates, bitrix templates и папке обработчика. Шаблон только выводит данные из params и не меняет заказ."
tags: [bitrix, sale, payments, description, template, business-values]
---

# Описание обработчика и шаблон оплаты

## Описание

Файл `.description.php` возвращает описание платежной системы и бизнес-значений. Бизнес-значения связывают параметры обработчика с полями оплаты, заказа, пользователя, компании или фиксированными значениями.

Шаблон платежной системы выводит форму, кнопку, ссылку или QR-код. Он не должен менять заказ, выполнять HTTP-запросы к платежному сервису или устанавливать статус оплаты.

## Границы

- Покрывает: `.description.php` с массивом `$data` и `CODES`, бизнес-значения, порядок поиска шаблона и шаблон без платежной логики.
- Не покрывает: класс обработчика и обработку уведомлений платежного сервиса.
- Смежное — `@docs/modules/sale/payments/handler.md` и `@docs/modules/sale/payments/process-request.md`.

## Параметры

Фрагмент `.description.php`: массив `$data` с описанием обработчика и бизнес-значений обязателен, массив `$description` добавляет текстовое описание.

```php
$data = [
    'NAME' => 'Local Card',
    'SORT' => 500,
    'CODES' => [
        'SHOP_ID' => [
            'NAME' => 'Идентификатор магазина',
            'DESCRIPTION' => 'Shop ID во внешней платежной системе',
            'SORT' => 100,
            'GROUP' => 'CONNECT_SETTINGS',
            'DEFAULT' => [
                'PROVIDER_KEY' => 'VALUE',
                'PROVIDER_VALUE' => '',
            ],
        ],
        'SECRET_KEY' => [
            'NAME' => 'Секретный ключ',
            'DESCRIPTION' => 'Ключ для проверки подписи входящего запроса',
            'SORT' => 150,
            'GROUP' => 'CONNECT_SETTINGS',
            'DEFAULT' => [
                'PROVIDER_KEY' => 'VALUE',
                'PROVIDER_VALUE' => '',
            ],
        ],
        'PAYMENT_ID' => [
            'NAME' => 'Идентификатор оплаты',
            'SORT' => 200,
            'GROUP' => 'PAYMENT',
            'DEFAULT' => [
                'PROVIDER_KEY' => 'PAYMENT',
                'PROVIDER_VALUE' => 'ID',
            ],
        ],
    ],
];

$description = [
    'MAIN' => 'Принимает оплату картой через внешний платежный сервис.',
];
```

`BaseServiceHandler::showTemplate()` передает в шаблон два набора данных: бизнес-значения из `CODES`, полученные `BusinessValue::get()`, и дополнительные параметры из `setExtraParams()`. В шаблоне они доступны в массиве `$params`.

Порядок поиска шаблона:

1. `/local/templates/<шаблон_сайта>/payment/<код_обработчика>/template/<имя>.php`
2. `/local/templates/.default/payment/<код_обработчика>/template/<имя>.php`
3. `/bitrix/templates/<шаблон_сайта>/payment/<код_обработчика>/template/<имя>.php`
4. `/bitrix/templates/.default/payment/<код_обработчика>/template/<имя>.php`
5. папка `template` внутри обработчика платежной системы

Пути с `.default` добавляются в поиск только когда текущий шаблон сайта отличается от `.default`.

## Пример

```php
<?php
/** @var array $params */
/** @var \Bitrix\Sale\Payment $payment */

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

$paymentUrl = (string)($params['PAYMENT_URL'] ?? '');
$paymentSum = (float)($params['PAYMENT_SUM'] ?? 0);
?>

<?php if ($paymentUrl !== ''): ?>
    <form action="<?= htmlspecialcharsbx($paymentUrl) ?>" method="post">
        <input type="hidden" name="payment_id" value="<?= (int)$payment->getId() ?>">
        <button type="submit">
            Оплатить <?= \SaleFormatCurrency($paymentSum, $payment->getField('CURRENCY')) ?>
        </button>
    </form>
<?php endif; ?>
```

В шаблоне можно выводить данные из `$params`, идентификатор и сумму оплаты, ссылку или форму, подготовленную обработчиком, и QR-код, если обработчик передал его в параметры.

## Антипаттерны

### ❌ Изменение системной платежной системы в `/bitrix/modules/sale/handlers/paysystem/`
**Почему плохо:** изменения потеряются при обновлении ядра.
**Как надо:** скопировать шаблон в `/local/templates/.../payment/...`.

### ❌ Вычисление подписи в шаблоне
**Почему плохо:** шаблон получает подготовленные данные и не должен обращаться к платежному API.
**Как надо:** выполнять подпись и запросы в обработчике.

## Чек-лист

- [ ] `.description.php` возвращает массив `$data` с `CODES`?
- [ ] Шаблон не выполняет HTTP-запросы и не устанавливает статус оплаты?
- [ ] Пользовательский шаблон лежит в `/local/templates/...`, а не в `/bitrix/modules`?
- [ ] Данные в шаблон приходят через `$params`?
- [ ] Подпись и запросы к сервису выполняются в обработчике?

## Связанные разделы

- @docs/modules/sale/payments/handler.md — класс обработчика.
- @docs/modules/sale/payments/process-request.md — обработка уведомлений.
- @docs/modules/sale/payments/pay-flow.md — запуск оплаты и шаблон.
