---
title: "Собственный провайдер данных"
description: "Реализация DataProvider: загрузка объекта, getFields, isLoaded, hasAccess, Nameable и проверка структуры перед генерацией."
ai_summary: "Собственный провайдер наследует DataProvider и реализует Nameable, загружает объект один раз в конструкторе, описывает поля в getFields и проверяет доступ в hasAccess. Требования: isRootProvider, getLangName, отсутствие загрузки связей в getFields."
tags: [bitrix, documentgenerator, dataprovider, custom, nameable, hasaccess]
---

# Собственный провайдер данных

## Описание

Собственный провайдер объединяет загрузку исходного объекта, описание полей и
проверку доступа. В примере ниже показан провайдер заказа, который возвращает
номер и дату заказа, данные клиента и список позиций.

Методы `OrderRepository::getById()` и `ClientRepository::getById()` возвращают
массив данных или `null`, если объект не найден. Для данных заказа используются
внутренние ключи `NUMBER`, `DATE`, `CLIENT_ID` и `ITEM_ROWS`. Ключ `ITEM_ROWS`
не совпадает с кодом поля `ITEMS`, поэтому базовый `getValue()` вызовет
обработчик поля, а не вернет исходный массив напрямую.

Провайдер принимает идентификатор заказа, загружает данные один раз и описывает
простое, вложенное и множественное поля. Пространство имен
`MyCompany\Orders` используется только в примере.

## Границы

- Покрывает: реализацию `DataProvider` с `Nameable`: загрузку в конструкторе, `getFields()`, `isLoaded()`, `hasAccess()`, `isRootProvider()`.
- Не покрывает: формат описания полей и регистрацию провайдера.
- Смежное — `@docs/modules/documentgenerator/data-providers/describing-fields.md`; `@docs/modules/documentgenerator/data-providers/access-and-registry.md`.

## Как выбрать

- Провайдер описывает корневой объект — `isRootProvider()` возвращает `true`.
- Связи нужны не в каждом поле — загружайте их в обработчике `VALUE`.

## Параметры

- `__construct($source, array $options)` — загрузка объекта в `$this->data`.
- `getLangName(): string` — локализованное название для реестра.
- `isRootProvider(): bool` — признак корневого провайдера.
- `hasAccess($userId): bool` — права на исходный объект.
- `getFields(): array` — карта полей.
- `isLoaded(): bool` — признак загруженного объекта.

## Пример

```php
namespace MyCompany\Orders\Document;

use MyCompany\Orders\Access\OrderAccess;
use MyCompany\Orders\OrderRepository;
use Bitrix\DocumentGenerator\DataProvider;
use Bitrix\DocumentGenerator\DataProvider\ArrayDataProvider;
use Bitrix\DocumentGenerator\Nameable;

class OrderDataProvider extends DataProvider implements Nameable
{
    public function __construct($source, array $options = [])
    {
        parent::__construct($source, $options);

        $orderId = (int)$source;
        $this->data = $orderId > 0
            ? OrderRepository::getById($orderId)
            : null;
    }

    public static function getLangName(): string
    {
        return 'Заказ';
    }

    public function isRootProvider(): bool
    {
        return true;
    }

    public function hasAccess($userId): bool
    {
        return $this->isLoaded()
            && OrderAccess::canRead((int)$this->getSource(), (int)$userId);
    }

    public function getFields(): array
    {
        if ($this->fields === null)
        {
            $this->fields = [
                'NUMBER' => [
                    'TITLE' => 'Номер заказа',
                    'REQUIRED' => 'Y',
                ],
                'CLIENT' => [
                    'TITLE' => 'Клиент',
                    'VALUE' => [$this, 'getClientId'],
                    'PROVIDER' => ClientDataProvider::class,
                ],
                'ITEMS' => [
                    'TITLE' => 'Позиции заказа',
                    'VALUE' => [$this, 'getItems'],
                    'PROVIDER' => ArrayDataProvider::class,
                    'OPTIONS' => [
                        'ITEM_PROVIDER' => LineDataProvider::class,
                        'ITEM_NAME' => 'ITEM',
                        'ITEM_TITLE' => 'Позиция заказа',
                    ],
                ],
            ];
        }

        return $this->fields;
    }

    public function getClientId(): ?int
    {
        $clientId = (int)($this->data['CLIENT_ID'] ?? 0);

        return $clientId > 0 ? $clientId : null;
    }

    public function getItems(): array
    {
        $items = [];
        foreach ($this->data['ITEM_ROWS'] ?? [] as $itemData)
        {
            $provider = DataProviderManager::getInstance()->getDataProvider(
                LineDataProvider::class,
                $itemData,
                [],
                $this
            );

            if ($provider !== null)
            {
                $items[] = $provider;
            }
        }

        return $items;
    }
}
```

## Антипаттерны

### ❌ Проверка доступа только по наличию записи
**Почему плохо:** запись существует, но пользователь не имеет права её читать. Генерация раскроет данные.
**Как надо:** обращаться к модели прав исходного модуля в `hasAccess()`.

### ❌ Загрузка всех связанных объектов в конструкторе
**Почему плохо:** растет число запросов даже для неиспользуемых полей.
**Как надо:** загружать связи в обработчиках `VALUE` только при чтении поля.

## Чек-лист

- [ ] Класс наследует `DataProvider` и реализует `Nameable`?
- [ ] `isRootProvider()` возвращает `true` для корневого провайдера?
- [ ] Объект загружается один раз, а `hasAccess()` проверяет права на него?
- [ ] Связанные объекты загружаются в `VALUE`, а не в `getFields()`?
- [ ] `getFields()` не выполняет запросов к базе?

## Связанные разделы

- @docs/modules/documentgenerator/data-providers/describing-fields.md — карта полей.
- @docs/modules/documentgenerator/data-providers/nested-and-multiple.md — вложенные провайдеры.
- @docs/modules/documentgenerator/data-providers/access-and-registry.md — регистрация и доступ.
- @docs/modules/documentgenerator/performance/data-optimization.md — число запросов.
