---
title: "Создание типа смарт-процесса"
description: "Проверка прав и лимита, generateName, настройки нового Type и save: создание таблиц, направления по умолчанию и прав фоновой задачей."
ai_summary: "Тип создают через класс из getDynamicTypeDataClass. save() создает таблицы элементов и направление со стадиями, а права ролей записываются фоновой задачей после хита. Повторный запуск создает второй тип."
tags: [bitrix, crm, smart-process, create, savetype]
---

# Создание типа смарт-процесса

## Описание

Метод `Container::getDynamicTypeDataClass()` возвращает имя ORM-класса типов, по умолчанию `TypeTable`. Вызывайте методы класса через это имя, а не через `TypeTable` напрямую: метод берет класс из `ServiceLocator`, поэтому код продолжит работать, если класс типов заменят.

Метод `save()` нового объекта `Type` создает таблицы элементов и направление по умолчанию со стадиями. CRM записывает начальные права ролей на направление фоновой задачей после завершения текущего хита. Не проверяйте права обычных пользователей на новый тип в том же хите: результат будет неполным.

ORM-класс типов сам не проверяет права пользователя и ограничения тарифа или лицензии. Выполните обе проверки до создания объекта: `dynamicType()->canAdd()` и `isCreateTypeRestricted()`. Метод `canAdd()` без аргумента проверяет права администратора CRM.

Метод `generateName($title)` формирует уникальное внутреннее имя типа из названия. Имя состоит из латинских букв и цифр и начинается с заглавной буквы. Метод возвращает `null`, если за несколько попыток не удалось подобрать свободное имя. Поле `CODE` хранит символьный код, по которому модуль найдет тип повторно; CRM не проверяет уникальность этого кода.

## Границы

- Покрывает: создание типа через класс из `getDynamicTypeDataClass()`: `save()`, `generateName()`, проверки `canAdd()` и `isCreateTypeRestricted()`.
- Не покрывает: изменение настроек существующего типа и поиск уже созданного типа по коду.
- Смежное — `@docs/modules/crm/smart-processes/type-settings.md`; `@docs/modules/crm/smart-processes/find-type.md`.

## Как выбрать

- Тип создается впервые — проверьте `canAdd()` и `isCreateTypeRestricted()` до `save()`.
- После ошибки нужен повтор — ищите тип по `CODE`, а не создавайте второй.

## Параметры

- `getDynamicTypeDataClass()` — имя ORM-класса типов;
- `generateName($title)` — внутреннее имя или `null`;
- `createObject()` — новый объект `Type`;
- `setTitle()`, `setName()`, `setCode()`, `setCreatedBy()` — свойства типа;
- `save()` — создание таблиц и направления.

## Пример

Создайте тип «Заявки на оборудование» со стадиями, клиентом и наблюдателями от имени пользователя `$userId`.

```php
use Bitrix\Crm\Restriction\RestrictionManager;
use Bitrix\Crm\Service\Container;

$container = Container::getInstance();
if (!$container->getUserPermissions($userId)->dynamicType()->canAdd())
{
    throw new \RuntimeException('Нет права создавать смарт-процессы');
}

$restriction = RestrictionManager::getDynamicTypesLimitRestriction();
if ($restriction->isCreateTypeRestricted())
{
    throw new \RuntimeException($restriction->getCreateTypeRestrictedError()->getMessage());
}

$title = 'Заявки на оборудование';
$typeDataClass = $container->getDynamicTypeDataClass();
$name = $typeDataClass::generateName($title);
if ($name === null)
{
    throw new \RuntimeException('Не удалось сформировать имя типа');
}

$type = $typeDataClass::createObject();
$type->setTitle($title);
$type->setName($name);
$type->setCode('equipment_request');
$type->setCreatedBy($userId);
$type->setIsStagesEnabled(true);
$type->setIsClientEnabled(true);
$type->setIsObserversEnabled(true);

$result = $type->save();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}

$entityTypeId = $type->getEntityTypeId();
```

## Антипаттерны

### ❌ Проверка прав на новый тип в том же хите
**Почему плохо:** права ролей записываются фоновой задачей после завершения хита, поэтому результат окажется неполным.
**Как надо:** проверять права в следующем запросе или после выполнения фоновой задачи.

### ❌ Повторный запуск создания после ошибки
**Почему плохо:** при каждом сохранении CRM выдает новый `entityTypeId`, поэтому появится второй тип с тем же названием.
**Как надо:** перед повтором найти тип по коду и продолжить работу с ним.

### ❌ Опора на общий контекст CRM в фоновом коде
**Почему плохо:** без `setCreatedBy()` ORM-класс берет текущего пользователя из контекста, которого в фоновой задаче может не быть.
**Как надо:** явно задавать автора типа.

## Чек-лист

- [ ] До `save()` вызваны `canAdd()` и `isCreateTypeRestricted()`?
- [ ] Имя получено через `generateName()`, и случай `null` обработан?
- [ ] Автор задан через `setCreatedBy()`, а не взят из контекста?
- [ ] Повтор после ошибки ищет тип по `CODE`, а не создает новый?
- [ ] Права на новый тип не проверяются в том же хите?

## Связанные разделы

- @docs/modules/crm/smart-processes/type-settings.md — настройки типа.
- @docs/modules/crm/smart-processes/find-type.md — поиск типа по коду.
- @docs/modules/crm/smart-processes/bind-types.md — связи с другими типами.
