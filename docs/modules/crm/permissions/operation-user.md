---
title: "Запуск операции от имени пользователя"
description: "Service\\Context и setUserId: контекст операции, проверка результата по кодам ошибок, повторное чтение после изменения и пробелы в проверках прав."
ai_summary: "По умолчанию операция проверяет права при launch(). Чтобы использовать права сотрудника, создают Service\\Context, задают setUserId и передают в getAddOperation, getUpdateOperation или getDeleteOperation. Объект прав сам контекст не задает."
tags: [bitrix, crm, permissions, context, operation]
---

# Запуск операции от имени пользователя

## Описание

По умолчанию операция фабрики проверяет права при `launch()`. Чтобы она использовала права сотрудника `$userId`, выполните три шага:

1. Создайте объект `Bitrix\Crm\Service\Context`.
2. Задайте в нем ID сотрудника методом `setUserId()`.
3. Передайте контекст в `getAddOperation()`, `getUpdateOperation()` или `getDeleteOperation()` и запустите операцию.

Объект `$permissions` нужен для предварительной проверки. Сам по себе он не задает пользователя операции.

Проверяйте результат операции через `isSuccess()`. Если метод вернул `false`, `getErrors()` даст ошибки, а `getCode()` — их коды. Записывайте в журнал ID элемента и коды, но не показывайте техническое сообщение пользователю. Если для диагностики нужны сообщения из `getErrorMessages()`, проверьте, нет ли в них данных клиента.

## Границы

- Покрывает: `Service\Context`, `setUserId()`, передачу контекста в операции, проверку `Result` и повторное чтение.
- Не покрывает: проверки прав по действиям и отбор доступных записей.
- Смежное — `@docs/modules/crm/permissions/check-access.md`: проверки по действиям; `@docs/modules/crm/items/update-fields.md`: изменение элемента.

## Как выбрать

- Если операцию запускает фоновое задание — задавать пользователя через `setUserId()` в контексте.
- Если ответ зависит от сохраненного значения — читать элемент заново, а не возвращать прежний объект.

## Параметры

- `(new Context())->setUserId($userId)` — контекст пользователя;
- `getUpdateOperation($deal, $context)` — операция изменения с контекстом;
- `getAddOperation($item, $context)`, `getDeleteOperation($item, $context)` — другие операции;
- `$result->isSuccess()`, `getErrors()`, `getCode()` — проверка результата.

## Пример

Измените название сделки от имени сотрудника и проверьте сохраненное значение.

```php
// Проверьте право до изменения элемента. Операция проверит его повторно при запуске
if (!$permissions->item()->canUpdateItem($deal))
{
    throw new \RuntimeException('Нет права изменить сделку');
}

$newTitle = 'Новое название';
$deal->set(\Bitrix\Crm\Item::FIELD_NAME_TITLE, $newTitle);

// Контекст задает сотрудника, от имени которого операция проверит права
$context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
$result = $factory->getUpdateOperation($deal, $context)->launch();

// Запишите коды ошибок в журнал, а в исключение передайте общее сообщение
if (!$result->isSuccess())
{
    $errorCodes = [];
    foreach ($result->getErrors() as $error)
    {
        $errorCodes[] = (string)$error->getCode();
    }

    error_log(sprintf(
        'CRM: не удалось изменить сделку ID %d, коды ошибок: %s',
        $deal->getId(),
        implode(', ', $errorCodes)
    ));
    throw new \RuntimeException('Не удалось изменить сделку');
}

// Прочитайте сделку заново с учетом прав и проверьте сохраненное название
$updatedDeals = $factory->getItemsFilteredByPermissions([
    'filter' => ['=ID' => $deal->getId()],
], $userId);
$updatedDeal = $updatedDeals[0] ?? null;
if ($updatedDeal === null)
{
    throw new \RuntimeException('Сделка больше недоступна для чтения');
}
if ($updatedDeal->get(\Bitrix\Crm\Item::FIELD_NAME_TITLE) !== $newTitle)
{
    throw new \RuntimeException('Название сделки отличается от ожидаемого');
}
```

## Антипаттерны

### ❌ Передача объекта `$permissions` вместо контекста
**Почему плохо:** объект прав не задает пользователя операции, поэтому проверка выполнится от пользователя окружения.
**Как надо:** создавать `Service\Context` и задавать `setUserId()`.

### ❌ Ожидание проверки прав от методов реквизитов и `bindItems()`
**Почему плохо:** `EntityRequisite::add()`, `update()`, `delete()` и `RelationManager::bindItems()` права не проверяют.
**Как надо:** проверять доступ по правилам соответствующего объекта до вызова.

### ❌ Возврат данных из объекта, загруженного до операции
**Почему плохо:** сотрудник мог потерять доступ после изменения, и прежний объект содержит уже недоступные данные.
**Как надо:** отвечать только по результату повторной выборки.

## Чек-лист

- [ ] Контекст создан через `new Context()` и `setUserId()`?
- [ ] В операцию передан контекст, а не объект `$permissions`?
- [ ] Коды ошибок записаны в журнал без технического текста для пользователя?
- [ ] Ответ построен по результату повторной выборки?
- [ ] Права проверены для реквизитов и `bindItems()` вручную?

## Связанные разделы

- @docs/modules/crm/permissions/check-access.md — проверки по действиям.
- @docs/modules/crm/permissions/read-filtered.md — чтение с учетом прав.
- @docs/modules/crm/items/update-fields.md — изменение элемента.
