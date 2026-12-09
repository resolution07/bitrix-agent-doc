---
title: "Тип смарт-процесса и его элемент"
description: "Различие ID типа и entityTypeId, методы getId и getEntityTypeId, проверка isPossibleDynamicTypeId и ResolveName."
ai_summary: "ID типа адресует запись в TypeTable, entityTypeId — фабрику, элементы, связи и ссылки. Значения не связаны: подставлять одно вместо другого нельзя. entityTypeId выдает CRM при создании типа."
tags: [bitrix, crm, smart-process, entitytypeid, type]
---

# Тип смарт-процесса и его элемент

## Описание

Тип смарт-процесса задает структуру, а элемент хранит данные одной записи. Тип «Заявки на оборудование» определяет стадии и поля, а каждая заявка — отдельный элемент этого типа.

У типа есть два числовых идентификатора с разным назначением.

| Идентификатор | Метод объекта `Type` | Где нужен |
|---|---|---|
| ID типа | `getId()` | Запись о типе в `TypeTable` и метод `Container::getType($id)` |
| `entityTypeId` | `getEntityTypeId()` | Методы `Container::getFactory()` и `Container::getTypeByEntityTypeId()`, связи, ссылки и элементы |

Класс `Container` — это `Bitrix\Crm\Service\Container`. Его методы вызывают у объекта `Container::getInstance()`.

Во всех операциях с элементами передавайте `entityTypeId`. ID типа нужен только для работы с самой записью о типе. Значения ID типа и `entityTypeId` не связаны друг с другом. Не подставляйте одно вместо другого. CRM выдает `entityTypeId` при создании типа: не вычисляйте его и не проверяйте по фиксированному диапазону.

Метод `CCrmOwnerType::isPossibleDynamicTypeId($entityTypeId)` отличает значения пользовательских смарт-процессов от служебных и готовых типов. Метод не проверяет, существует ли тип. Для этой проверки вызовите `Container::getTypeByEntityTypeId()`. Метод `CCrmOwnerType::ResolveName($entityTypeId)` возвращает символьное имя вида `DYNAMIC_<entityTypeId>`.

Счета, смарт-документы и документы кадрового электронного документооборота используют тот же механизм типов, но это не пользовательские смарт-процессы: для них `isPossibleDynamicTypeId()` возвращает `false`.

## Границы

- Покрывает: различие `getId()` и `getEntityTypeId()`, методы `getType()`, `getTypeByEntityTypeId()`, `isPossibleDynamicTypeId()` и `ResolveName()`.
- Не покрывает: работу с элементами типа и повторный поиск типа по коду.
- Смежное — `@docs/modules/crm/smart-processes/find-type.md`; `@docs/modules/crm/smart-processes/dynamic-items.md`.

## Как выбрать

- Работаете с записью о типе — используйте `getId()` и `getType($id)`.
- Работаете с элементами, связями и ссылками — используйте `getEntityTypeId()`.
- Нужно проверить существование типа — `getTypeByEntityTypeId()`, а не `isPossibleDynamicTypeId()`.

## Параметры

- `getId()` — ID записи типа;
- `getEntityTypeId()` — идентификатор для фабрики и элементов;
- `getType($id)` — тип по ID записи;
- `getTypeByEntityTypeId($entityTypeId)` — тип по `entityTypeId` или `null`;
- `isPossibleDynamicTypeId($entityTypeId)` — похоже ли значение на пользовательский тип.

## Пример

```php
$container = \Bitrix\Crm\Service\Container::getInstance();
$type = $container->getTypeByEntityTypeId($entityTypeId);
if ($type === null)
{
    throw new \RuntimeException('Смарт-процесс не найден');
}

$typeRecordId = $type->getId();
$entityTypeId = $type->getEntityTypeId();
$factory = $container->getFactory($entityTypeId);
```

## Антипаттерны

### ❌ Передача ID записи типа в `getFactory()`
**Почему плохо:** фабрика ожидает `entityTypeId`, а ID типа относится к другой таблице, поэтому метод вернет `null`.
**Как надо:** использовать `getEntityTypeId()` объекта `Type`.

### ❌ Вычисление `entityTypeId` по названию или диапазону
**Почему плохо:** значение выдает CRM при создании типа, и любая формула даст неверный идентификатор.
**Как надо:** сохранять `entityTypeId` в настройках модуля.

## Чек-лист

- [ ] В `getFactory()` и операции передается `getEntityTypeId()`, а не `getId()`?
- [ ] `entityTypeId` берется из объекта типа или настроек, а не вычисляется?
- [ ] Существование типа проверяется `getTypeByEntityTypeId()`?
- [ ] Служебные типы отсеиваются через `isPossibleDynamicTypeId()`?

## Связанные разделы

- @docs/modules/crm/smart-processes/find-type.md — поиск типа повторно.
- @docs/modules/crm/smart-processes/dynamic-items.md — работа с элементами.
- @docs/modules/crm/architecture/item-type-and-id.md — тип и ID элемента.
