---
title: "Поиск типа смарт-процесса по коду"
description: "Хранение entityTypeId в настройках модуля, поиск по CODE в коллекции типов, отклонение дублей и проверка getTypeByEntityTypeId."
ai_summary: "entityTypeId хранят в настройках модуля через Option. Если значения нет, тип ищут по символьному коду в коллекции типов и отбирают пользовательские через isPossibleDynamicTypeId. Дубли кода отклоняют."
tags: [bitrix, crm, smart-process, findtype, option]
---

# Поиск типа смарт-процесса по коду

## Описание

Храните `entityTypeId` созданного типа в настройках своего модуля. Это значение не меняется за время жизни типа. Если сохраненного значения нет, найдите тип по символьному коду в коллекции типов.

Метод `Container::getDynamicTypesMap()->getTypesCollection()` возвращает все типы, создание которых завершено. Коллекция содержит служебные типы счетов и документов, поэтому отберите пользовательские смарт-процессы через `CCrmOwnerType::isPossibleDynamicTypeId()`.

CRM не проверяет уникальность кода, поэтому пример отклоняет дубль, а не выбирает первый найденный тип. Если тип не найден, создайте его или остановите сценарий. Не передавайте `null` в методы, которые ожидают `entityTypeId`.

Метод `Container::getTypeByEntityTypeId($entityTypeId)` возвращает объект типа или `null`. Результат `null` означает, что для этого `entityTypeId` нет готового к работе типа: например, тип удален в предыдущем хите, еще не завершил создание или значение относится к сделке. Метод `Container::getType($id)` ищет тип по ID записи и работает так же.

## Границы

- Покрывает: хранение `entityTypeId` в `Option`, поиск по `CODE` в `getTypesCollection()`, фильтр `isPossibleDynamicTypeId()` и проверку `getTypeByEntityTypeId()`.
- Не покрывает: создание, настройку и удаление типа.
- Смежное — `@docs/modules/crm/smart-processes/type-vs-item.md`; `@docs/modules/crm/smart-processes/delete-type.md`.

## Как выбрать

- Идентификатор уже сохранен — читайте его через `Option::get()`.
- Сохраненного значения нет — ищите тип по `CODE` в коллекции типов.
- Найдено несколько типов с кодом — остановите сценарий, а не берите первый.

## Параметры

- `Option::get($moduleId, $key, 0)` — сохраненный `entityTypeId`;
- `getTypesCollection()` — все завершенные типы;
- `isPossibleDynamicTypeId()` — фильтр пользовательских типов;
- `$type->getCode()` — символьный код;
- `Option::set($moduleId, $key, $value)` — сохранение идентификатора.

## Пример

Получите `entityTypeId` из настроек модуля `my.module`. Если значения нет, найдите тип с кодом `equipment_request` и сохраните результат.

```php
use Bitrix\Crm\Service\Container;
use Bitrix\Main\Config\Option;

$entityTypeId = (int)Option::get('my.module', 'equipment_request_type_id', 0);
if ($entityTypeId <= 0 || Container::getInstance()->getTypeByEntityTypeId($entityTypeId) === null)
{
    $entityTypeId = null;
    $foundIds = [];
    $types = Container::getInstance()->getDynamicTypesMap()->getTypesCollection();
    foreach ($types as $type)
    {
        if (
            \CCrmOwnerType::isPossibleDynamicTypeId($type->getEntityTypeId())
            && $type->getCode() === 'equipment_request'
        )
        {
            $foundIds[] = $type->getEntityTypeId();
        }
    }

    if (count($foundIds) > 1)
    {
        throw new \RuntimeException('Найдено несколько типов с кодом equipment_request');
    }

    if (count($foundIds) === 1)
    {
        $entityTypeId = $foundIds[0];
        Option::set('my.module', 'equipment_request_type_id', (string)$entityTypeId);
    }
}
```

## Антипаттерны

### ❌ Выбор первого типа с совпавшим кодом
**Почему плохо:** CRM не гарантирует уникальность кода, поэтому можно подключиться к чужому или старому типу.
**Как надо:** собирать все совпадения и при нескольких отклонять сценарий.

### ❌ Передача `null` вместо `entityTypeId`
**Почему плохо:** методы фабрики и контейнера ожидают числовой идентификатор, а `null` приведет к фабрике `null` или ошибке.
**Как надо:** останавливать сценарий, если тип не найден.

### ❌ Включение служебных типов счетов и документов
**Почему плохо:** коллекция содержит служебные типы, и работа с ними как с пользовательским смарт-процессом нарушит настройки.
**Как надо:** фильтровать через `isPossibleDynamicTypeId()`.

## Чек-лист

- [ ] `entityTypeId` читается из `Option::get()`, а при отсутствии ищется по `CODE`?
- [ ] Результат поиска фильтруется через `isPossibleDynamicTypeId()`?
- [ ] При нескольких совпадениях кода сценарий останавливается?
- [ ] Найденный `entityTypeId` сохраняется через `Option::set()`?
- [ ] `null` не передается в `getFactory()` и другие методы?

## Связанные разделы

- @docs/modules/crm/smart-processes/type-vs-item.md — различие идентификаторов.
- @docs/modules/crm/smart-processes/create-type.md — создание типа.
- @docs/modules/crm/smart-processes/delete-type.md — удаление типа.
