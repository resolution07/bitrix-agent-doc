---
title: "ORM D7: события сущностей и регистрация обработчиков"
description: "События ORM OnBeforeAdd, OnAdd, OnAfterAdd, OnBeforeUpdate, OnBeforeDelete и другие: параметры, возможности обработчика и три способа регистрации через EventManager."
ai_summary: "События ORM срабатывают при add/update/delete до валидации, перед SQL и после операции. Статический метод onBeforeAdd — для правил сущности; addEventHandler — на время запроса; registerEventHandler — постоянная регистрация из InstallDB."
tags: [bitrix, d7, orm, events, eventmanager, datamanager]
---

# ORM D7: события сущностей и регистрация обработчиков

## Описание

События ORM срабатывают при `add`, `update` и `delete`: до проверки данных, перед
SQL-запросом и после успешной операции. Используйте их, чтобы нормализовать
значения, остановить операцию с ошибкой или выполнить связанное действие после
сохранения.

Возможности обработчика зависят от типа события:

- в `OnBeforeAdd` и `OnBeforeUpdate` можно вернуть `EventResult`, чтобы изменить
  поля, исключить поля из операции или прервать операцию ошибкой;
- в `OnBeforeDelete` через `EventResult` можно вернуть ошибку и прервать
  удаление;
- в `OnAdd`, `OnUpdate`, `OnDelete` и событиях `OnAfter*` обычно выполняют
  сопутствующую логику: логирование, очистку кеша или запуск связанных действий.

`Bitrix\Main\ORM\EventManager` регистрирует обработчик для конкретного класса
сущности и события. Обработчик получает объект `Bitrix\Main\ORM\Event`.

Обработчик подключают тремя способами:

- статическим методом класса-наследника `DataManager` — для правил самой
  сущности: нормализации полей, обязательных проверок, запрета удаления;
- через `EventManager::addEventHandler()` — для временной регистрации;
- через `EventManager::registerEventHandler()` — для постоянной регистрации
  обработчиков модуля или интеграции.

`addEventHandler()` регистрирует обработчик только на время текущего запроса:
вызывайте метод на каждом запросе — в `/local/php_interface/init.php` или в
`include.php` модуля. `registerEventHandler()` сохраняет регистрацию в базе
данных: вызывайте его один раз в `InstallEvents()` установщика модуля, а в
`UnInstallEvents()` удаляйте через `unRegisterEventHandler()`.

## Границы

- Покрывает: события `OnBeforeAdd`, `OnAdd`, `OnAfterAdd`, `OnBeforeUpdate`, `OnBeforeDelete` и три способа регистрации через `EventManager`.
- Не покрывает: `modifyFields`, `unsetFields` и `addError` в обработчиках.
- Смежное — `@docs/orm/entity-operations/events-modify-and-errors.md`, `@docs/orm/entity-operations/crud-add.md`.

## Как выбрать

- Если это правило самой сущности — статический метод `onBeforeAdd` в `DataManager`.
- Если регистрация нужна на время запроса — `addEventHandler()` на каждом запросе.
- Если регистрация нужна постоянная — `registerEventHandler()` из `InstallEvents()`.

## Параметры

| Событие | Когда срабатывает | Основные параметры |
|---|---|---|
| `OnBeforeAdd` | При подготовке новой записи к добавлению | `fields`, `object` |
| `OnAdd` | При добавлении записи перед SQL-запросом | `fields`, `object` (копия) |
| `OnAfterAdd` | После успешного добавления | `primary`, `fields`, `object` |
| `OnBeforeUpdate` | При подготовке записи к обновлению | `primary`, `fields`, `object` |
| `OnUpdate` | При обновлении перед SQL-запросом | `primary`, `fields`, `object` |
| `OnAfterUpdate` | После успешного обновления | `primary`, `fields`, `object` |
| `OnBeforeDelete` | При подготовке записи к удалению | `primary`, `object` (без `fields`) |
| `OnDelete` | При удалении перед SQL-запросом | `primary`, `object` |
| `OnAfterDelete` | После успешного удаления | `primary`, `object` |

## Пример

```php
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\EventManager;
use SomePartner\MyBooksCatalog\BookTable;
use SomePartner\MyBooksCatalog\EventHandler;

EventManager::getInstance()->addEventHandler(
    BookTable::class,
    DataManager::EVENT_ON_BEFORE_ADD,
    [EventHandler::class, 'normalizeBookBeforeAdd']
);
```

```php
use Bitrix\Main\ORM\Data\DataManager;
use Bitrix\Main\ORM\EventManager;
use SomePartner\MyBooksCatalog\BookTable;
use SomePartner\MyBooksCatalog\EventHandler;

EventManager::getInstance()->registerEventHandler(
    BookTable::class,
    DataManager::EVENT_ON_BEFORE_ADD,
    'somepartner.mybookscatalog',
    EventHandler::class,
    'normalizeBookBeforeAdd'
);
```

## Антипаттерны

### ❌ Постоянная логика в addEventHandler в init.php
**Почему плохо:** регистрация действует только на время запроса; если файл не
подключен в каком-то сценарии (CLI, агент, AJAX), обработчик не сработает.
**Как надо:** для правил сущности использовать статический метод `onBeforeAdd`
в классе `DataManager`, а для интеграций — `registerEventHandler()` из
`InstallEvents()`.

## Чек-лист

- [ ] Постоянные обработчики зарегистрированы через `registerEventHandler()`?
- [ ] `addEventHandler()` вызывается на каждом запросе, включая CLI и агенты?
- [ ] В `UnInstallEvents()` вызывается `unRegisterEventHandler()`?
- [ ] Обработчик получает объект `Bitrix\Main\ORM\Event`?

## Связанные разделы

- @docs/orm/entity-operations/events-modify-and-errors.md — `modifyFields`, `unsetFields`, `addError`.
- @docs/orm/entity-operations/crud-add.md — операция `add`.
