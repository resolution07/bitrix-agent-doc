---
title: "Создание элемента CRM"
description: "createItem, getAddOperation и launch: установка начальной стадии, контекст пользователя, проверка результата и защита от дублей при повторе."
ai_summary: "createItem($data) создает объект без записи в CRM. Операция getAddOperation()->launch() проверяет данные и права, сохраняет элемент и выполняет связанные действия. После успеха getId() возвращает ID."
tags: [bitrix, crm, items, create, operation]
---

# Создание элемента CRM

## Описание

Метод фабрики `createItem($data = [])` создает объект без записи в CRM. Необязательный массив `$data` задает начальные значения полей. Получите операцию `getAddOperation()` и вызовите `launch()`. Метод `isSuccess()` результата сообщает, завершилась ли операция, а `getErrorMessages()` возвращает сообщения об ошибках. После успешного добавления метод `getId()` созданного объекта возвращает его ID.

Для сделки заранее определите пользователя и доступную ему начальную стадию. Метод `setStartStageIdPermittedForUser($item, $userId)` установит первую разрешенную стадию нового элемента и вернет ее код либо `null`. Если подходящей стадии нет, не запускайте добавление. У разных типов набор обязательных полей может отличаться.

## Границы

- Покрывает: `createItem()`, `setStartStageIdPermittedForUser()`, `getAddOperation()->launch()`, контекст пользователя и `getId()`.
- Не покрывает: изменение существующего элемента, обязательные поля и поиск дублей по внешнему ключу.
- Смежное — `@docs/modules/crm/items/update-fields.md`: изменение; `@docs/modules/crm/integration/match-records.md`: поиск по внешнему ключу.

## Как выбрать

- Если запись могла уже создаться во внешней системе — искать по внешнему ключу до `createItem()`.
- Если `setStartStageIdPermittedForUser()` вернул `null` — не запускать добавление.

## Параметры

- `createItem($data)` — объект `Item` в памяти;
- `setStartStageIdPermittedForUser($item, $userId)` — код начальной стадии или `null`;
- `getAddOperation($item, $context)` — операция добавления;
- `launch()` — проверка, запись и связанные действия;
- `getId()` — ID созданной записи.

## Пример

Создайте сделку с названием от имени пользователя `$userId`, который задан кодом приложения и имеет положительный ID.

```php
if (!\Bitrix\Main\Loader::includeModule('crm'))
{
    throw new \RuntimeException('Не удалось подключить модуль CRM');
}

$factory = \Bitrix\Crm\Service\Container::getInstance()->getFactory(\CCrmOwnerType::Deal);
if ($factory === null)
{
    throw new \RuntimeException('Фабрика сделок недоступна');
}

$deal = $factory->createItem();
$deal->set(\Bitrix\Crm\Item::FIELD_NAME_TITLE, 'Новая сделка');

$startStageId = $factory->setStartStageIdPermittedForUser($deal, $userId);
if ($startStageId === null)
{
    throw new \RuntimeException('Нет доступной начальной стадии сделки');
}

$context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
$result = $factory->getAddOperation($deal, $context)->launch();

if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$dealId = $deal->getId();
```

После успешного `launch()` переменная `$dealId` содержит ID сделки. Прочитайте ее по этому ID, когда нужно подтвердить сохраненные значения перед ответом внешней системе.

Для другого типа не копируйте набор полей сделки без проверки: обязательные поля, стадии и доступные операции могут отличаться.

## Антипаттерны

### ❌ Повторный `createItem()` после ошибки без проверки
**Почему плохо:** операция могла сохранить элемент до ошибки связанного действия, поэтому повтор создаст дубль.
**Как надо:** перед повтором найти элемент по внешнему ключу или проверить фактический ID и состояние CRM.

### ❌ Запуск добавления без доступной начальной стадии
**Почему плохо:** если `setStartStageIdPermittedForUser()` вернул `null`, у пользователя нет права добавить элемент ни в одну стадию, и операция завершится отказом.
**Как надо:** проверять результат метода и не запускать добавление при `null`.

## Чек-лист

- [ ] Контекст операции создан с `setUserId()` нужного сотрудника?
- [ ] Код начальной стадии проверен на `null` до `launch()`?
- [ ] Результат `isSuccess()` проверен, а `getErrorMessages()` разобраны?
- [ ] Перед повтором после ошибки проверено отсутствие дубля?
- [ ] Набор полей взят для своего типа, а не скопирован со сделки?

## Связанные разделы

- @docs/modules/crm/items/update-fields.md — изменение элемента.
- @docs/modules/crm/stages/create-in-category.md — создание в выбранном направлении.
- @docs/modules/crm/fields/required-fields.md — обязательные поля операции.
- @docs/modules/crm/integration/match-records.md — поиск по внешнему ключу перед созданием.
