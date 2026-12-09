---
title: "Действия операции CRM"
description: "Operation\\Action: ACTION_BEFORE_SAVE и ACTION_AFTER_SAVE, addAction, порядок sort, возврат Result с ошибкой и сравнение значений через getItemBeforeSave."
ai_summary: "Action::process(Item) возвращает Result и может остановить операцию. Действие до сохранения работает после штатных проверок, действие после сохранения не откатывает запись. Ошибку возвращают через Result, а не исключением."
tags: [bitrix, crm, events, operation, action]
---

# Действия операции CRM

## Описание

Класс `Bitrix\Crm\Service\Operation\Action` задает метод `process(Item $item): Result`. Операция передает ему текущий элемент и контекст. Действие возвращает `Bitrix\Main\Result`, а для отказа добавляет в результат `Bitrix\Main\Error`.

Метод `Operation::addAction($actionPlacement, $action, $sort = 500)` добавляет действие и возвращает текущую операцию. Аргумент `$actionPlacement` задает момент выполнения, `$action` содержит экземпляр действия, `$sort` определяет порядок внутри этого момента. Меньшее значение выполняется раньше. Если значение уже занято, операция увеличивает его до свободного. Учитывайте действия, которые добавила сама фабрика.

| Момент | Состояние элемента | Что означает ошибка действия |
|---|---|---|
| `Operation::ACTION_BEFORE_SAVE` | Включенные проверки операции уже пройдены, основная запись еще не выполнена | Останавливает операцию до основной записи |
| `Operation::ACTION_AFTER_SAVE` | Основная запись и предыдущие успешные этапы уже выполнены | Останавливает дальнейшую цепочку, но не откатывает выполненную запись |

Операция прекращает текущую цепочку на первом неуспешном результате действия. Для ожидаемого отказа возвращайте `Result` с ошибкой. Исключение не является заменой такого результата и может прервать вызывающий PHP-код.

В действии `ACTION_AFTER_SAVE` метод `getItemBeforeSave()` возвращает копию элемента, которую операция сделала перед основной записью. Копия уже содержит подготовленные изменения. Чтобы получить исходное сохраненное значение поля, используйте `remindActual()`, а не обычный `get()` этой копии.

## Границы

- Покрывает: `Operation\Action::process()`, `ACTION_BEFORE_SAVE`, `ACTION_AFTER_SAVE`, `addAction()`, `sort`, `getItemBeforeSave()`.
- Не покрывает: события CRM, подмену фабрики и общий порядок этапов операции.
- Смежное — `@docs/modules/crm/events/factory-override.md`: действие для всех операций; `@docs/modules/crm/architecture/operation-lifecycle.md`: этапы операции.

## Как выбрать

- Если отказ должен остановить запись — `ACTION_BEFORE_SAVE` с `Result` и `Error`.
- Если нужно состояние до сохранения после записи — `ACTION_AFTER_SAVE` с `getItemBeforeSave()`.

## Параметры

- `addAction($placement, $action, $sort = 500)` — добавить действие;
- `ACTION_BEFORE_SAVE`, `ACTION_AFTER_SAVE` — моменты выполнения;
- `process(Item $item): Result` — логика действия;
- `getItemBeforeSave()` — копия элемента до сохранения;
- `remindActual($fieldName)` — исходное значение поля;
- `getContext()->getUserId()` — пользователь операции.

## Пример

Действие проверяет название и меняет только текущий объект в памяти.

```php
<?php

namespace Example\Crm;

use Bitrix\Crm\Item;
use Bitrix\Crm\Service\Operation\Action;
use Bitrix\Main\Error;
use Bitrix\Main\Result;
use CCrmOwnerType;

final class NormalizeDealTitle extends Action
{
    public function process(Item $item): Result
    {
        $result = new Result();
        if ($item->getEntityTypeId() !== CCrmOwnerType::Deal)
        {
            return $result;
        }

        $title = (string)$item->get(Item::FIELD_NAME_TITLE);
        $normalizedTitle = trim($title);

        if ($normalizedTitle === '')
        {
            $result->addError(new Error(
                'Укажите непустое название сделки',
                'EMPTY_DEAL_TITLE'
            ));

            return $result;
        }

        if ($normalizedTitle !== $title)
        {
            $item->set(Item::FIELD_NAME_TITLE, $normalizedTitle);
        }

        return $result;
    }
}
```

Подключение к одной операции:

```php
$operation = $factory->getUpdateOperation($item, $context);
$operation->addAction(Operation::ACTION_BEFORE_SAVE, new NormalizeDealTitle());

$result = $operation->launch();
if (!$result->isSuccess())
{
    throw new RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

## Антипаттерны

### ❌ Выброс исключения вместо `Result` с ошибкой
**Почему плохо:** исключение прерывает вызывающий PHP-код и не дает операции обработать отказ штатно.
**Как надо:** добавлять `Bitrix\Main\Error` в результат действия.

### ❌ Изменение полей в `ACTION_AFTER_SAVE`
**Почему плохо:** изменение объекта после записи само по себе не сохраняет новые значения.
**Как надо:** переносить нормализацию в действие до сохранения.

### ❌ Использование действия как обработчика каждого сохранения
**Почему плохо:** при отсутствии изменений операция обновления завершается до выполнения действий.
**Как надо:** не полагаться на действие для подтверждения факта вызова.

## Чек-лист

- [ ] Отказ возвращается как `Result` с `Error`, а не исключением?
- [ ] Нормализация полей выполняется в `ACTION_BEFORE_SAVE`?
- [ ] Учтены порядок `sort` и действия, добавленные фабрикой?
- [ ] Для исходного значения используется `remindActual()`, а не `get()` копии?

## Связанные разделы

- @docs/modules/crm/events/before-save-events.md — событие до записи.
- @docs/modules/crm/events/factory-override.md — действие для всех операций типа.
- @docs/modules/crm/architecture/operation-lifecycle.md — этапы операции.
