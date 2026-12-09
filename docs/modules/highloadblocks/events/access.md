---
title: "Права доступа к записям Highload-блока"
description: "getOperationsName, операции hl_element_read, write и delete, проверка в фоне и в стандартных компонентах."
ai_summary: "HighloadBlockRightsTable::getOperationsName возвращает операции текущего пользователя: hl_element_read, hl_element_write, hl_element_delete. Права действуют на блок целиком, не на запись. Администратор проходит без проверки. В фоне $USER может отсутствовать."
tags: [bitrix, highloadblock, access, rights, permissions, operations]
---

# Права доступа к записям Highload-блока

## Описание

Правило доступа связывает Highload-блок, код доступа и задачу. Код доступа
обозначает пользователя, группу или другую аудиторию подсистемы доступа.
Задача объединяет разрешенные операции.

Метод `Bitrix\Highloadblock\HighloadBlockRightsTable::getOperationsName()`
возвращает операции, разрешенные текущему пользователю для блока. Метод
использует авторизованного пользователя из глобальной переменной `$USER`.

| Операция | Что разрешает в коде проекта |
|---|---|
| `hl_element_read` | Читать записи |
| `hl_element_write` | Добавлять и изменять записи |
| `hl_element_delete` | Удалять записи |

Разрешенные операции действуют на Highload-блок целиком. Они не ограничивают
доступ к отдельной записи по владельцу, подразделению, статусу или другому полю.
Если проекту нужны такие ограничения, после проверки операции блока отдельно
проверьте поля записи и контекст пользователя.

Административные страницы модуля предоставляют администратору полный доступ.
В коде проекта сначала проверьте, является ли пользователь администратором.
Для остальных пользователей найдите нужную операцию в результате
`getOperationsName()`.

Проверка прав и ORM-операция выполняются раздельно. Не используйте только
параметры HTTP-запроса для выбора идентификатора блока, записи или операции.

## Границы

- Покрывает: `HighloadBlockRightsTable::getOperationsName()`, операции `hl_element_read`, `hl_element_write`, `hl_element_delete`, права на блок целиком и админ-обход.
- Не покрывает: события записей и параметр `CHECK_PERMISSIONS` компонентов.
- События — `@docs/modules/highloadblocks/events/event-model.md`; `CHECK_PERMISSIONS` — `@docs/modules/highloadblocks/components/list.md`.

## Параметры

- `getOperationsName([$highloadBlockId])` — операции по блокам.
- `hl_element_read` — чтение.
- `hl_element_write` — добавление и изменение.
- `hl_element_delete` — удаление.
- `CHECK_PERMISSIONS` — параметр компонентов.
- `$USER->IsAdmin()` — административный обход.

## Пример

```php
use Bitrix\Highloadblock\HighloadBlockRightsTable;

global $USER;

$requiredOperation = 'hl_element_write';
$isAllowed = $USER->IsAdmin();

if (!$isAllowed)
{
    $operationsByBlock = HighloadBlockRightsTable::getOperationsName([
        $highloadBlockId,
    ]);
    $operations = $operationsByBlock[$highloadBlockId] ?? [];

    $isAllowed = in_array($requiredOperation, $operations, true);
}

if (!$isAllowed)
{
    throw new \RuntimeException(
        'Недостаточно прав для изменения записи Highload-блока'
    );
}

$updateResult = $dataClass::update($recordId, $fields);

if (!$updateResult->isSuccess())
{
    throw new \RuntimeException(
        implode('; ', $updateResult->getErrorMessages())
    );
}
```

## Антипаттерны

### ❌ Проверка только `CHECK_PERMISSIONS` компонента
**Почему плохо:** параметр защищает только запрос самого компонента и не распространяется на прямые вызовы динамического класса.
**Как надо:** отдельно проверять операцию перед ORM-вызовом в шаблоне, AJAX-обработчике и контроллере.

### ❌ Подмена отсутствующего пользователя администратором в фоне
**Почему плохо:** системная операция получает полный доступ и может изменить данные без ограничений.
**Как надо:** передать подтвержденный контекст пользователя, использовать сервисного пользователя или правила собственного сервиса.

### ❌ Ожидание ограничения на уровне записи
**Почему плохо:** операции действуют на блок целиком. Пользователь с `hl_element_read` прочитает все записи.
**Как надо:** дополнительно проверять поля записи и контекст пользователя.

## Чек-лист

- [ ] Перед ORM-вызовом проверена нужная операция `hl_element_*`?
- [ ] Для администратора проверка выполняется через `$USER->IsAdmin()`?
- [ ] Учтено, что права действуют на блок целиком, а не на запись?
- [ ] Ограничения по владельцу или статусу записи проверяются отдельно?
- [ ] В фоне используется подтвержденный контекст пользователя, а не подмена администратором?

## Связанные разделы

- @docs/modules/highloadblocks/events/event-model.md — события записей.
- @docs/modules/highloadblocks/components/list.md — `CHECK_PERMISSIONS`.
- @docs/modules/highloadblocks/records/read.md — чтение записей.
- @docs/security/access-control.md — общие принципы прав.
