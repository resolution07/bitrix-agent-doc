---
title: "Обработчик платежной системы"
description: "Структура папки обработчика, класс наследника ServiceHandler и методы распознавания, запуска оплаты и обработки ответа."
ai_summary: "Обработчик размещают в /local/php_interface/include/sale_payment/<код>/ с handler.php, .description.php и template. Класс наследуется от ServiceHandler и реализует initiatePay(), getPaymentIdFromRequest(), processRequest(), sendResponse()."
tags: [bitrix, sale, payments, handler, servicehandler, custom]
---

# Обработчик платежной системы

## Описание

Собственный обработчик нужен, когда проект подключает новый платежный сервис или меняет платежный сценарий существующей системы.

Размещайте пользовательские обработчики в директории `/local/php_interface/include/sale_payment/`. Папка обработчика должна содержать:

- `handler.php` — класс обработчика;
- `.description.php` — описание платежной системы и бизнес-значений;
- `template/template.php` — шаблон вывода формы или ссылки оплаты, если необходимо.

Класс автоматизированного обработчика наследуется от `Bitrix\Sale\PaySystem\ServiceHandler`.

## Границы

- Покрывает: папку `/local/php_interface/include/sale_payment/<код>/`, класс `ServiceHandler`, `initiatePay()`, `getPaymentIdFromRequest()`, `processRequest()` и `sendResponse()`.
- Не покрывает: `.description.php`, шаблон оплаты и обработку уведомлений на странице.
- Смежное — `@docs/modules/sale/payments/description-and-template.md` и `@docs/modules/sale/payments/process-request.md`.

## Параметры

| Метод | Роль |
|---|---|
| `getCurrencyList()` | Список валют, с которыми работает обработчик |
| `getIndicativeFields()` | Поля, по которым система распознает запрос обработчика |
| `isMyResponseExtended()` | Проверка идентификатора конкретной настройки платежной системы |
| `initiatePay()` | Подготовка платежного сценария и `ServiceResult` |
| `getPaymentIdFromRequest()` | Поиск оплаты по входящему запросу сервиса |
| `processRequest()` | Проверка ответа сервиса и данные для оплаты |
| `sendResponse()` | Результат применения уведомления для сервиса |

## Пример

```php
namespace Sale\Handlers\PaySystem;

use Bitrix\Main\Request;
use Bitrix\Sale\Payment;
use Bitrix\Sale\PaySystem\ServiceHandler;
use Bitrix\Sale\PaySystem\ServiceResult;
use Bitrix\Sale\PriceMaths;

class LocalCardHandler extends ServiceHandler
{
    public function getCurrencyList()
    {
        return ['RUB'];
    }

    public static function getIndicativeFields()
    {
        return [
            'handler' => 'local_card',
        ];
    }

    protected static function isMyResponseExtended(Request $request, $paySystemId)
    {
        return (int)$request->get('pay_system_id') === (int)$paySystemId;
    }

    public function initiatePay(Payment $payment, ?Request $request = null)
    {
        $result = new ServiceResult();

        $paymentUrl = 'https://pay.example.com/invoice/' . $payment->getId();

        $this->setExtraParams([
            'PAYMENT_URL' => $paymentUrl,
            'PAYMENT_SUM' => $payment->getSum(),
        ]);

        $templateResult = $this->showTemplate($payment, 'template');
        if (!$templateResult->isSuccess())
        {
            return $templateResult;
        }

        $result->setPaymentUrl($paymentUrl);
        $result->setTemplate($templateResult->getTemplate());
        $result->setPsData([
            'PS_INVOICE_ID' => (string)$payment->getId(),
            'PS_RESPONSE_DATE' => new \Bitrix\Main\Type\DateTime(),
        ]);

        return $result;
    }

    public function getPaymentIdFromRequest(Request $request)
    {
        return (int)$request->get('payment_id');
    }

    public function processRequest(Payment $payment, Request $request)
    {
        $result = new ServiceResult();

        $amount = (string)$request->get('amount');
        $currency = (string)$request->get('currency');

        $payload = (string)$request->get('pay_system_id')
            . '|'
            . (string)$request->get('payment_id')
            . '|'
            . (string)$request->get('status')
            . '|'
            . $amount
            . '|'
            . $currency
        ;
        $expectedSignature = hash_hmac(
            'sha256',
            $payload,
            (string)$this->getBusinessValue($payment, 'SECRET_KEY')
        );

        if (!hash_equals($expectedSignature, (string)$request->get('signature')))
        {
            $result->addError(new \Bitrix\Main\Error('Подпись запроса не прошла проверку'));
            return $result;
        }

        $paymentCurrency = (string)$payment->getField('CURRENCY');
        if ($currency !== $paymentCurrency)
        {
            $result->addError(new \Bitrix\Main\Error('Валюта платежа не совпадает'));
            return $result;
        }

        $requestSum = PriceMaths::roundByFormatCurrency($amount, $paymentCurrency);
        $paymentSum = PriceMaths::roundByFormatCurrency(
            $payment->getSum(),
            $paymentCurrency
        );
        if ($requestSum !== $paymentSum)
        {
            $result->addError(new \Bitrix\Main\Error('Сумма платежа не совпадает'));
            return $result;
        }

        if ((string)$request->get('status') !== 'paid')
        {
            $result->addError(new \Bitrix\Main\Error('Платеж не подтвержден'));
            return $result;
        }

        if ($payment->isPaid())
        {
            return $result;
        }

        $result->setOperationType(ServiceResult::MONEY_COMING);
        $result->setPsData([
            'PS_STATUS' => 'Y',
            'PS_STATUS_CODE' => 'paid',
            'PS_SUM' => (float)$amount,
            'PS_CURRENCY' => $currency,
            'PS_RESPONSE_DATE' => new \Bitrix\Main\Type\DateTime(),
        ]);

        return $result;
    }

    public function sendResponse(ServiceResult $result, Request $request)
    {
        global $APPLICATION;

        $APPLICATION->restartBuffer();
        header('Content-Type: text/plain; charset=UTF-8');

        echo $result->isResultApplied() ? 'OK' : 'ERROR';
        die();
    }
}
```

В примере сервис передает поля `handler`, `pay_system_id`, `payment_id`, `status`, `amount`, `currency` и `signature`. Перед проверкой запроса задайте бизнес-значение `SECRET_KEY`. Обработчик строит подписываемую строку в порядке `pay_system_id|payment_id|status|amount|currency`; алгоритм и состав данных замените на требования конкретного сервиса.

## Антипаттерны

### ❌ Проверка оплаты только по факту обращения к обработчику
**Почему плохо:** страница уведомления доступна без авторизации, и обращение не подтверждает платеж.
**Как надо:** проверять подпись, статус операции, идентификатор оплаты, сумму и валюту.

### ❌ Повторное изменение статуса при повторном уведомлении
**Почему плохо:** сервис может повторить запрос и создать повторное списание или возврат.
**Как надо:** проверять `isPaid()` и возвращать успешный результат без типа операции.

### ❌ Вычисление подписи в шаблоне
**Почему плохо:** шаблон не должен выполнять платежные операции и обращаться к API.
**Как надо:** держать проверки и подписи в обработчике.

## Чек-лист

- [ ] Класс наследуется от `Bitrix\Sale\PaySystem\ServiceHandler`?
- [ ] `processRequest()` проверяет подпись, статус, сумму и валюту?
- [ ] Повторное уведомление не создает вторую операцию (`isPaid()`)?
- [ ] `getIndicativeFields()` возвращает признаки, отличающие запрос?
- [ ] `sendResponse()` отдает ожидаемый сервисом ответ?

## Связанные разделы

- @docs/modules/sale/payments/description-and-template.md — описание и шаблон.
- @docs/modules/sale/payments/process-request.md — обработка уведомлений.
- @docs/modules/sale/payments/refunds.md — возвраты в обработчике.
