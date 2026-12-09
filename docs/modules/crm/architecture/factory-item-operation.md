---
title: "Модель Factory → Item → Operation"
description: "Основные объекты локального API CRM: Container, Factory, Item, Context, Operation и Result, их роли и маршрут работы с элементом."
ai_summary: "Container возвращает фабрику по entityTypeId. Фабрика читает элементы, создает объекты в памяти и формирует операции. Операция проверяет данные и права, сохраняет элемент и возвращает Bitrix\\Main\\Result."
tags: [bitrix, crm, architecture, factory, operation, item]
---

# Модель Factory → Item → Operation

## Описание

API CRM работает с записью через ее тип. Сервисный контейнер `Bitrix\Crm\Service\Container` возвращает фабрику для выбранного типа. Фабрика загружает элемент, а операция проверяет и сохраняет изменения. Назначение лидов, сделок, контактов и других объектов описано в разделе о введении в CRM.

Объекты отвечают за выбор типа, загрузку записи, изменение полей и сохранение.

## Границы

- Покрывает: объекты `Container`, `Factory`, `Item`, `Context`, `Operation`, `Result` и маршрут работы с элементом.
- Не покрывает: идентификаторы элемента, порядок этапов операции и обработку ошибок.
- Смежное — `@docs/modules/crm/architecture/item-type-and-id.md`: тип и идентификатор; `@docs/modules/crm/architecture/operation-lifecycle.md`: этапы сохранения.

## Как выбрать

- Если нужно прочитать элемент — `Factory::getItem()` с проверкой на `null`.
- Если нужен новый элемент — `createItem()` и `getAddOperation()`.
- Если нужно изменить элемент — `getUpdateOperation()` и `launch()`.

## Параметры

| Объект | Что делает | Что возвращает |
|---|---|---|
| `CCrmOwnerType` | Содержит идентификаторы готовых типов CRM | `entityTypeId` |
| `Bitrix\Crm\Service\Container` | Возвращает сервисы CRM и фабрику по `entityTypeId` | Объект `Factory` или `null` |
| `Bitrix\Crm\Service\Factory` | Читает элементы своего типа, создает объекты в памяти и формирует операции | `Item`, список элементов или `Operation` |
| `Bitrix\Crm\Item` | Хранит поля одного элемента, его тип и ID | Значения полей в памяти |
| `Bitrix\Crm\Service\Context` | Задает пользователя, от имени которого выполняется операция | Контекст для операции |
| `Bitrix\Crm\Service\Operation` | Проверяет данные и права, сохраняет элемент и запускает разрешенные действия CRM | `Bitrix\Main\Result` |
| `Bitrix\Main\Result` | Хранит ошибки и данные, которые вернула операция | Признак успеха и список ошибок |
| `Bitrix\Crm\ItemIdentifier` | Хранит тип и ID конкретного элемента, при необходимости — ID категории | Составной идентификатор элемента |
| `Bitrix\Crm\RelationIdentifier` | Хранит типы родителя и потомка | Описание направления связи между типами |

Объекты образуют последовательный маршрут от типа к результату операции.

```plain text
entityTypeId → Container → Factory
                           ├─ getItem() / createItem() → Item
                           └─ getAddOperation() / getUpdateOperation()
                              / getDeleteOperation() → Operation → Result
```

## Пример

Порядок работы с элементом для типа с фабрикой: определить `entityTypeId`, получить фабрику и проверить результат, загрузить или создать элемент, задать поля, получить операцию, вызвать `launch()` и проверить `Result`.

```php
$factory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Deal);
if ($factory === null)
{
    throw new \RuntimeException('Фабрика сделок недоступна');
}

$deal = $factory->getItem(123);
if ($deal === null)
{
    throw new \RuntimeException('Сделка не найдена');
}

$deal->set(\Bitrix\Crm\Item::FIELD_NAME_TITLE, 'Новое название');
$context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
$result = $factory->getUpdateOperation($deal, $context)->launch();

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Использование `getFactory()` без проверки на `null`
**Почему плохо:** метод возвращает `null` для типа без фабрики или при неверном `entityTypeId`. Вызов метода у `null` прерывает выполнение фатальной ошибкой.
**Как надо:** проверять результат и использовать профильный API объекта, если фабрики нет.

### ❌ Запись через ORM в обход операции
**Почему плохо:** прямая запись не выполняет проверки, не пишет историю, не отправляет события и не запускает автоматизацию CRM.
**Как надо:** сохранять элемент через `getAddOperation()`, `getUpdateOperation()` или `getDeleteOperation()`.

## Чек-лист

- [ ] Результат `getFactory()` проверен на `null`?
- [ ] Элемент сохраняется через операцию фабрики, а не через ORM?
- [ ] Контекст операции создан с нужным `userId`?
- [ ] После `launch()` проверен `Result::isSuccess()`?

## Связанные разделы

- @docs/modules/crm/architecture/item-type-and-id.md — тип и идентификатор элемента.
- @docs/modules/crm/architecture/operation-lifecycle.md — этапы сохранения и результат.
- @docs/modules/crm/items/get-items.md — чтение элемента и списка.
- @docs/modules/crm/permissions/operation-user.md — запуск операции от имени пользователя.
