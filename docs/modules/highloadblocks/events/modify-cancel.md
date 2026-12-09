---
title: "Изменение данных и отмена операции в обработчике"
description: "EventResult::modifyFields, unsetFields, EntityError, FieldError и запрет удаления по состоянию записи."
ai_summary: "modifyFields заменяет поля перед проверкой и сохранением, unsetFields исключает поле. EntityError отменяет операцию и попадает в Result, FieldError привязан к полю. OnBeforeDelete может запретить удаление по oldFields без дополнительного запроса."
tags: [bitrix, highloadblock, events, modifyfields, entityerror, cancel]
---

# Изменение данных и отмена операции в обработчике

## Описание

Обработчик `OnBeforeAdd` или `OnBeforeUpdate` может вернуть
`Bitrix\Main\ORM\EventResult`. Метод `modifyFields()` заменяет указанные поля
перед проверкой пользовательских полей и сохранением.

Если несколько обработчиков изменяют одно поле, итог зависит от порядка их
выполнения. Не распределяйте одно правило нормализации между несколькими
подписками.

Метод `unsetFields()` исключает поля из операции. Для `update()` это позволяет
пропустить изменение отдельного поля без ошибки. Если вызывающий код должен
получить сообщение о запрете, верните ошибку вместо исключения поля.

Добавьте `Bitrix\Main\ORM\EntityError` в результат события `OnBeforeAdd`,
`OnBeforeUpdate` или `OnBeforeDelete`. Динамический класс прекратит операцию,
а ошибка попадет в результат `add()`, `update()` или `delete()`.

Для ошибки конкретного поля используйте `Bitrix\Main\ORM\Fields\FieldError`.
Передайте объект поля из `$event->getEntity()->getField('UF_CODE')` и текст
ошибки. `EntityError` подходит для правила, которое относится ко всей записи
или нескольким полям.

События удаления передают прежние значения в `oldFields`. Это позволяет
проверить состояние без дополнительного запроса.

## Границы

- Покрывает: `EventResult::modifyFields()`, `unsetFields()`, `EntityError`, `FieldError` и запрет удаления по `oldFields`.
- Не покрывает: таблицу событий и обработку `Result` операций записи.
- Таблица событий — `@docs/modules/highloadblocks/events/event-model.md`; ошибки записи — `@docs/modules/highloadblocks/records/errors.md`.

## Как выбрать

- Нужно заменить значения перед проверкой и сохранением — `modifyFields()`.
- Нужно исключить поле из операции без ошибки — `unsetFields()`.
- Нужно отменить операцию с сообщением в `Result` — `EntityError`.
- Ошибка относится к одному полю — `FieldError` с объектом поля.

## Параметры

- `modifyFields(array $fields)` — заменить значения.
- `unsetFields(array $codes)` — исключить поля из операции.
- `addError(new EntityError($message))` — отменить операцию.
- `FieldError` — ошибка конкретного поля.
- `$event->getParameter('oldFields')` — прежние значения.

## Пример

```php
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\EntityError;
use Bitrix\Main\ORM\Event;
use Bitrix\Main\ORM\EventManager;
use Bitrix\Main\ORM\EventResult;

EventManager::getInstance()->addEventHandler(
    $dataClass,
    DataManager::EVENT_ON_BEFORE_UPDATE,
    static function (Event $event): EventResult
    {
        $result = new EventResult();
        $fields = $event->getParameter('fields');
        $oldFields = $event->getParameter('oldFields');

        $codeIsChanged = array_key_exists('UF_CODE', $fields)
            && ($oldFields['UF_CODE'] ?? null) !== $fields['UF_CODE'];

        if ($codeIsChanged && ($oldFields['UF_CODE'] ?? '') !== '')
        {
            $result->addError(new EntityError(
                'Нельзя изменить внешний код существующей записи'
            ));
        }

        return $result;
    }
);
```

```php
EventManager::getInstance()->addEventHandler(
    $dataClass,
    DataManager::EVENT_ON_BEFORE_DELETE,
    static function (Event $event): EventResult
    {
        $result = new EventResult();
        $oldFields = $event->getParameter('oldFields');

        if ((int)($oldFields['UF_ACTIVE'] ?? 0) === 1)
        {
            $result->addError(new EntityError(
                'Сначала деактивируйте запись'
            ));
        }

        return $result;
    }
);
```

## Антипаттерны

### ❌ Нормализация одного поля в нескольких обработчиках
**Почему плохо:** итог зависит от порядка подписок, правило трудно предсказать.
**Как надо:** держать одно правило в одном обработчике.

### ❌ Ошибка через исключение вместо `EntityError`
**Почему плохо:** исключение прерывает PHP-код, а вызывающая сторона не получает контролируемый `Result`.
**Как надо:** добавлять `EntityError` в результат события.

## Чек-лист

- [ ] Нормализация одного поля выполняется в одном обработчике?
- [ ] Отмена операции сделана через `EntityError`, а не исключением?
- [ ] `FieldError` получает объект поля из `$event->getEntity()->getField()`?
- [ ] Для запрета удаления используется `oldFields` без дополнительного запроса?
- [ ] После `unsetFields()` вызывающая сторона не ждет сообщения об ошибке?

## Связанные разделы

- @docs/modules/highloadblocks/events/event-model.md — таблица событий.
- @docs/modules/highloadblocks/records/errors.md — обработка `Result`.
- @docs/modules/highloadblocks/records/write.md — операции записи.
- @docs/orm/entity-operations/events-and-handlers.md — общие события ORM.
