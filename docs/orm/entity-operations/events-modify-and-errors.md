---
title: "ORM D7: изменение полей и ошибки в событиях"
description: "Обработчики OnBeforeAdd и OnBeforeUpdate: modifyFields для нормализации, unsetFields для пропуска поля, addError с EntityError и FieldError для прерывания операции."
ai_summary: "modifyFields() заменяет набор изменений (не дополняет), unsetFields() исключает поле из операции, addError() принимает только ORM EntityError/FieldError. Обработчик обязан вернуть Bitrix\\Main\\ORM\\EventResult."
tags: [bitrix, d7, orm, events, modifyfields, validation]
---

# ORM D7: изменение полей и ошибки в событиях

## Описание

Метод `modifyFields()` меняет значения в `OnBeforeAdd` и `OnBeforeUpdate` — такой
обработчик подходит для нормализации данных перед валидацией и записью в базу.

Метод `unsetFields()` удаляет поле из данных операции. Используйте этот способ,
если обновление поля нужно пропустить без ошибки. Если после `unsetFields()` не
осталось полей для обновления, `update` завершится без ошибки и без изменения
записи.

Метод `addError()` прерывает операцию и добавляет ошибку в объект результата.
Он принимает только объекты `Bitrix\Main\ORM\EntityError` и
`Bitrix\Main\ORM\Fields\FieldError`; при передаче `Bitrix\Main\Error` PHP
выбросит `TypeError`.

В классе сущности может быть только один метод `onBeforeUpdate`: варианты
исключения поля и добавления ошибки нужно выбрать или объединить в одном методе.

## Границы

- Покрывает: `modifyFields()`, `unsetFields()`, `addError()` с `EntityError` и `FieldError`, обязательный возврат `EventResult`.
- Не покрывает: регистрацию обработчиков и список событий.
- Смежное — `@docs/orm/entity-operations/events-and-handlers.md`.

## Как выбрать

- Если значение нужно нормализовать — `modifyFields()`.
- Если поле нужно пропустить без ошибки — `unsetFields()`.
- Если операцию нужно прервать — `addError()` с `EntityError` или `FieldError`.

## Пример

Нормализация ISBN до проверки валидатором `/^\d{13}$/`: значение
`978-0321127426` сохраняется как `9780321127426`.

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Event;
use Bitrix\Main\ORM\EventResult;

class BookTable extends DataManager
{
    // getTableName() и getMap() — как в статье «Концепция ORM»

    public static function onBeforeAdd(Event $event): EventResult
    {
        $result = new EventResult();
        $fields = $event->getParameter('fields');

        if (isset($fields['ISBN']))
        {
            $result->modifyFields([
                'ISBN' => str_replace('-', '', $fields['ISBN']),
            ]);
        }

        return $result;
    }
}
```

Поле с валидатором:

```php
use Bitrix\Main\ORM\Fields\StringField;
use Bitrix\Main\ORM\Fields\Validators\RegExpValidator;

(new StringField('ISBN'))
    ->configureRequired()
    ->configureColumnName('ISBNCODE')
    ->addValidator(new RegExpValidator('/^\d{13}$/'))
;
```

Исключение поля из обновления без ошибки:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Event;
use Bitrix\Main\ORM\EventResult;

class BookTable extends DataManager
{
    // getTableName() и getMap() — как в статье «Концепция ORM»

    public static function onBeforeUpdate(Event $event): EventResult
    {
        $result = new EventResult();
        $fields = $event->getParameter('fields');

        if (isset($fields['ISBN']))
        {
            // ORM исключит поле из SQL-запроса на обновление
            $result->unsetFields(['ISBN']);
        }

        return $result;
    }
}
```

Прерывание обновления ошибкой поля:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\Localization\Loc;
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\Event;
use Bitrix\Main\ORM\EventResult;
use Bitrix\Main\ORM\Fields\FieldError;

class BookTable extends DataManager
{
    // getTableName() и getMap() — как в статье «Концепция ORM»

    public static function onBeforeUpdate(Event $event): EventResult
    {
        $result = new EventResult();
        $fields = $event->getParameter('fields');

        if (isset($fields['ISBN']))
        {
            $result->addError(new FieldError(
                $event->getEntity()->getField('ISBN'),
                Loc::getMessage('BOOK_ERROR_ISBN_CHANGE_DENIED')
            ));
        }

        return $result;
    }
}
```

Прерывание обновления ошибкой всей записи:

```php
namespace SomePartner\MyBooksCatalog;

use Bitrix\Main\Localization\Loc;
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\EntityError;
use Bitrix\Main\ORM\Event;
use Bitrix\Main\ORM\EventResult;

class BookTable extends DataManager
{
    // getTableName() и getMap() — как в статье «Концепция ORM»

    public static function onBeforeUpdate(Event $event): EventResult
    {
        $result = new EventResult();
        $fields = $event->getParameter('fields');

        if (empty($fields))
        {
            $result->addError(new EntityError(
                Loc::getMessage('BOOK_ERROR_EMPTY_UPDATE')
            ));
        }

        return $result;
    }
}
```

## Антипаттерны

### ❌ Повторный вызов modifyFields()
**Почему плохо:** метод заменяет набор изменений, а не дополняет его; второй
вызов молча отбрасывает первый набор.
**Как надо:** собирать все изменения в один массив и передавать одним вызовом.

### ❌ Возврат другого объекта из обработчика
**Почему плохо:** если статический метод вернет не `Bitrix\Main\ORM\EventResult`,
ORM заменит его пустым `EventResult`, и изменения не применятся. У
`Bitrix\Main\EventResult` другой конструктор и нет `modifyFields()`.
**Как надо:** всегда возвращать `Bitrix\Main\ORM\EventResult`.

## Чек-лист

- [ ] Все изменения собираются в один вызов `modifyFields()`?
- [ ] В `addError()` передаётся `EntityError` или `FieldError`, а не `Bitrix\Main\Error`?
- [ ] Обработчик возвращает именно `Bitrix\Main\ORM\EventResult`?
- [ ] В классе объявлен только один `onBeforeUpdate`?

## Связанные разделы

- @docs/orm/entity-operations/events-and-handlers.md — регистрация обработчиков.
- @docs/advanced/localization/language-files.md — языковые файлы для `Loc::getMessage()`.
