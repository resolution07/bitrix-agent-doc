---
title: "Собственный обработчик онлайн-кассы"
description: "Наследование от Cashbox, путь обработки чека, регистрация через OnGetCustomCashboxHandlers и локальная проверка тестового обработчика."
ai_summary: "Обработчик наследует Bitrix\\Sale\\Cashbox\\Cashbox и реализует buildCheckQuery(), printImmediately() и buildZReportQuery(). extractCheckData() возвращает ID локального чека, а при успехе — EXTERNAL_UUID и LINK_PARAMS. Регистрация — событием OnGetCustomCashboxHandlers."
tags: [bitrix, sale, cashbox, handler, integration, ffd]
---

# Собственный обработчик онлайн-кассы

## Описание

Создайте класс в пространстве имен проекта и унаследуйте его от `Bitrix\Sale\Cashbox\Cashbox`. Базовый класс требует, чтобы наследник формировал запросы чека и Z-отчета.

Путь обработки чека одинаков для тестового и рабочего обработчика: `buildCheckQuery()` преобразует объект `Check` в массив запроса провайдера, `printImmediately()` передает массив в транспорт, транспорт возвращает ответ, `applyCheckResult()` вызывает `extractCheckData()`, а `CheckManager::savePrintResult()` переводит локальный чек из `P` в `Y` или `E`.

## Границы

- Покрывает: наследование `Cashbox`, `buildCheckQuery()`, `printImmediately()`, `buildZReportQuery()`, `extractCheckData()`, регистрацию через `OnGetCustomCashboxHandlers`.
- Не покрывает: кассы платежных систем и события чеков.
- Смежное — `@docs/modules/sale/cashbox/paysystem.md`: касса платежной системы; `@docs/modules/sale/cashbox/events.md`: событие `OnGetCustomCashboxHandlers` и другие.

## Как выбрать

- Если сервис печатает синхронно — реализуйте `IPrintImmediately` и `printImmediately()`.
- Если сервис отдает состояние позже — реализуйте `ICheckable` и `check()`.
- Если сервис не печатает Z-отчеты — `buildZReportQuery()` возвращает пустой массив.

## Параметры

- `buildCheckQuery(Check $check): array` — обязательный метод, формирует запрос провайдера.
- `printImmediately(Check $check): Result` — реализуется с интерфейсом `IPrintImmediately`.
- `check(Check $check)` — реализуется с интерфейсом `ICheckable`, если сервис умеет отдавать состояние ранее отправленного чека.
- `buildZReportQuery($id): array` — запрос Z-отчета; пустой массив, если сервис их не печатает.
- `getName(): string`, `getFfdVersion(): ?float` — название и версия ФФД.
- `extractCheckData(array $data): array` — нормализация ответа: `ID`, `EXTERNAL_UUID`, `LINK_PARAMS` или `ERROR`.
- `getSettings($modelId = 0)` — дополнительные поля настроек кассы.

## Пример

```php
namespace Local\Sale\Cashbox;

use Bitrix\Sale\Cashbox\Cashbox;
use Bitrix\Sale\Cashbox\Check;
use Bitrix\Sale\Cashbox\Errors\Error as CashboxError;
use Bitrix\Sale\Cashbox\IPrintImmediately;
use Bitrix\Sale\Result;

class TestCashbox extends Cashbox implements IPrintImmediately
{
    public function buildCheckQuery(Check $check): array
    {
        $data = $check->getDataForCheck();

        return [
            'check_id' => (int)$check->getField('ID'),
            'total' => (float)$data['total_sum'],
            'currency' => (string)$data['currency'],
            'items' => $data['items'],
        ];
    }

    public function printImmediately(Check $check): Result
    {
        $query = $this->buildCheckQuery($check);
        $providerResponse = $this->sendTestRequest($query);

        return static::applyCheckResult($providerResponse);
    }

    public function buildZReportQuery($id): array
    {
        return [];
    }

    public static function getName(): string
    {
        return 'Тестовая касса';
    }

    public static function getFfdVersion(): ?float
    {
        return 1.05;
    }

    protected static function extractCheckData(array $data): array
    {
        $result = [
            'ID' => (int)$data['check_id'],
        ];

        if (($data['status'] ?? '') !== 'done')
        {
            $result['ERROR'] = [
                'TYPE' => CashboxError::TYPE,
                'MESSAGE' => (string)($data['error'] ?? 'Ошибка тестовой кассы'),
            ];

            return $result;
        }

        $result['EXTERNAL_UUID'] = (string)$data['external_id'];
        $result['LINK_PARAMS'] = $data['link_params'] ?? [];

        return $result;
    }
}
```

Регистрация обработчика:

```php
use Bitrix\Main\EventManager;
use Bitrix\Main\EventResult;
use Local\Sale\Cashbox\TestCashbox;

EventManager::getInstance()->addEventHandler(
    'sale',
    'OnGetCustomCashboxHandlers',
    static function (): EventResult
    {
        return new EventResult(
            EventResult::SUCCESS,
            [
                TestCashbox::class =>
                    '/local/php_interface/lib/sale/cashbox/testcashbox.php',
            ],
            'sale'
        );
    }
);
```

После регистрации создайте настройку кассы в административном интерфейсе и выберите новый обработчик: код регистрирует класс, но не создает запись кассы и не заполняет реквизиты подключения.

## Антипаттерны

### ❌ Добавление интерфейса только ради регистрации класса
**Почему плохо:** `IPrintImmediately` заставляет модуль вызывать `printImmediately()` при создании чека, а `ICheckable` — `check()` из агента.
**Как надо:** объявлять интерфейс только при реальной поддержке функции сервисом.

### ❌ Копирование версии ФФД `1.05` без проверки API
**Почему плохо:** версию задает `getFfdVersion()`, и она должна соответствовать возможностям провайдера и обработчика.
**Как надо:** уточнять поддерживаемую версию в документации кассового сервиса.

### ❌ Отсутствие преобразования ошибки провайдера в структуру модуля
**Почему плохо:** чек остается в состоянии ожидания печати без понятной причины.
**Как надо:** возвращать `ERROR` с типом и сообщением из `extractCheckData()`.

### ❌ Регистрация тестового обработчика на рабочей установке
**Почему плохо:** он переводит чек в успешное состояние без реальной фискализации.
**Как надо:** включать только на локальной или тестовой установке и отключать после проверки.

## Чек-лист

- [ ] Класс наследует `Bitrix\Sale\Cashbox\Cashbox` и реализует `buildCheckQuery()`?
- [ ] `IPrintImmediately` и `ICheckable` объявлены только при реальной поддержке функции сервисом?
- [ ] `extractCheckData()` возвращает `EXTERNAL_UUID` и `LINK_PARAMS` при успехе и `ERROR` при отказе?
- [ ] Версия из `getFfdVersion()` сверена с документацией кассового сервиса?
- [ ] Тестовый обработчик не зарегистрирован на рабочей установке?
- [ ] После регистрации создана настройка кассы и выбран новый обработчик?

## Связанные разделы

- @docs/modules/sale/cashbox/events.md — событие `OnGetCustomCashboxHandlers` и другие.
- @docs/modules/sale/cashbox/checks-errors.md — диагностика ошибок.
- @docs/modules/sale/cashbox/paysystem.md — касса платежной системы.
