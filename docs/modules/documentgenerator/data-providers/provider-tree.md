---
title: "Дерево провайдеров данных"
description: "Как DataProviderManager разрешает пути SOURCE.CLIENT.NAME, чем отличаются простое, вложенное и множественное поля."
ai_summary: "Документ начинает чтение с корневого провайдера SOURCE. Простое поле возвращает скаляр или Value, вложенное — другой провайдер, множественное — ArrayDataProvider. Менеджер переходит по точкам и кеширует провайдеры до конца скрипта."
tags: [bitrix, documentgenerator, dataprovider, manager, source, fields]
---

# Дерево провайдеров данных

## Описание

Провайдер данных связывает объект приложения с полями шаблона. Он принимает
исходное значение, загружает данные объекта, описывает доступные поля и
проверяет, может ли пользователь читать эти данные.

Документ начинает чтение данных с корневого провайдера `SOURCE`. Поля корневого
провайдера возвращают:

- простое поле — строку, число, логическое значение или объект `Value`;
- вложенное поле — другой провайдер;
- множественное поле — `ArrayDataProvider` с набором дочерних провайдеров.

```text
SOURCE: OrderDataProvider
├── NUMBER: string
├── DATE: Value\DateTime
├── CLIENT: ClientDataProvider
│   ├── NAME: string
│   └── EMAIL: string
└── ITEMS: ArrayDataProvider
    └── ITEM: LineDataProvider[]
        ├── NAME: string
        ├── QUANTITY: int
        └── PRICE: string
```

Для пути `SOURCE.CLIENT.NAME` менеджер сначала получает поле `CLIENT`, создает
`ClientDataProvider` и затем запрашивает у него `NAME`. Для поля
`SOURCE.ITEMS.ITEM.NAME` тело документа обходит элементы `ArrayDataProvider`
и получает `NAME` у каждого `LineDataProvider`.

Менеджер повторно использует провайдер для одинакового класса, исходного
значения и опций. Кеш действует до конца PHP-скрипта, поэтому после изменения
исходного объекта не читайте его через уже созданный провайдер.

## Границы

- Покрывает: разрешение путей `SOURCE.CLIENT.NAME` через `getDataProvider()`, `getDataProviderValue()`, `getProviderPlaceholders()` и виды полей.
- Не покрывает: описание полей и реализацию собственного провайдера.
- Смежное — `@docs/modules/documentgenerator/data-providers/describing-fields.md`; `@docs/modules/documentgenerator/data-providers/custom-provider.md`.

## Параметры

- `DataProviderManager::getInstance()` — экземпляр менеджера.
- `getDataProvider($class, $value, $options, $parent)` — создание провайдера.
- `getDataProviderValue($provider, $placeholder)` — значение по пути.
- `getProviderPlaceholders($class)` — список доступных путей.
- `checkDataProviderAccess($provider, $userId)` — проверка доступа с кешем.

## Пример

```php
use Bitrix\DocumentGenerator\DataProviderManager;

$manager = DataProviderManager::getInstance();
$provider = $manager->getDataProvider(OrderDataProvider::class, $sourceId);

if ($provider === null || !$provider->isLoaded())
{
    throw new \RuntimeException('Исходный объект не найден');
}

$clientName = $manager->getDataProviderValue($provider, 'CLIENT.NAME');
```

`false` может быть как признаком ошибки при разрешении пути, так и значением
самого поля. Пустая строка, `0` и `null` также могут быть корректными данными.

## Антипаттерны

### ❌ Повторное чтение измененного объекта через кешированный провайдер
**Почему плохо:** менеджер возвращает ранее созданный экземпляр, и данные остаются старыми.
**Как надо:** создавать новый провайдер в новом запросе после изменения объекта.

### ❌ Проверка результата только на `false`
**Почему плохо:** `false` не отличает ошибку пути от допустимого значения поля.
**Как надо:** учитывать тип поля и отдельно проверять описание в `getFields()`.

## Чек-лист

- [ ] Чтение начинается с корневого провайдера `SOURCE`?
- [ ] Путь разрешается через `getDataProviderValue()`, а не вручную?
- [ ] Результат `false` отличается от допустимого значения поля?
- [ ] Измененный объект не читается через кешированный провайдер?
- [ ] Для набора используется `ArrayDataProvider`?

## Связанные разделы

- @docs/modules/documentgenerator/data-providers/describing-fields.md — описание полей.
- @docs/modules/documentgenerator/data-providers/nested-and-multiple.md — вложенные и множественные провайдеры.
- @docs/modules/documentgenerator/data-providers/custom-provider.md — собственный провайдер.
- @docs/modules/documentgenerator/templates/placeholders.md — пути плейсхолдеров.
