---
title: "Связь типов смарт-процесса и других объектов"
description: "bindTypes, unbindTypes и areTypesBound: RelationIdentifier и Settings, поле PARENT_ID_*, включение клиента вместо отдельной связи."
ai_summary: "Связь типов разрешает привязывать элементы одного типа к другому. bindTypes принимает Relation с RelationIdentifier и Settings. Первый аргумент — родитель, второй — потомок. Проверка areTypesBound делает повтор безопасным."
tags: [bitrix, crm, smart-process, relations, bindtypes]
---

# Связь типов смарт-процесса и других объектов

## Описание

Связь между типами разрешает привязывать элементы одного типа к элементам другого. Например, связь «сделка — смарт-процесс» добавляет в элементы смарт-процесса поле `PARENT_ID_2`, где `2` — идентификатор типа сделки. Имя такого поля возвращает метод `ParentFieldManager::getParentFieldName($parentEntityTypeId)`.

Метод `Container::getRelationManager()` возвращает объект `RelationManager`. Метод `bindTypes()` этого объекта создает связь и принимает объект `Relation` с идентификатором `RelationIdentifier` и настройками `Relation\Settings`. Первый аргумент `RelationIdentifier` — тип родителя, второй — тип потомка.

Чтобы привязать элементы к контактам и компаниям, включите настройку `IS_CLIENT_ENABLED`. CRM сама свяжет тип с контактами и компаниями через поле клиента, отдельная связь типов не нужна.

Интерфейс CRM после сохранения типа отдельно записывает связи с другими типами. В PHP-коде тоже связывайте типы отдельным вызовом после создания. Метод `unbindTypes($identifier)` удаляет связь между типами. Удаление связи типов запрещает новые привязки, но не удаляет созданные ранее; поле `PARENT_ID_*` у потомков пропадает. Предопределенные связи CRM, например «контакт — сделка», удалить нельзя.

## Границы

- Покрывает: `bindTypes()`, `unbindTypes()`, `areTypesBound()`, `RelationIdentifier`, `Relation\Settings` и поле `PARENT_ID_*` у потомков.
- Не покрывает: привязку отдельного элемента к родителю и общие виды связей CRM.
- Смежное — `@docs/modules/crm/relations/smart-process-parent.md`; `@docs/modules/crm/relations/relation-types.md`.

## Как выбрать

- Нужна привязка элементов к контактам и компаниям — включите `IS_CLIENT_ENABLED`, отдельная связь типов не нужна.
- Нужна связь двух собственных типов — вызовите `bindTypes()` после проверки `areTypesBound()`.
- Связь больше не нужна — `unbindTypes()`, только если связь не предопределена.

## Параметры

- `new RelationIdentifier($parentEntityTypeId, $childEntityTypeId)` — пара типов;
- `(new Relation\Settings())->setIsChildrenListEnabled(true)` — показывать список потомков;
- `areTypesBound($identifier)` — есть ли связь;
- `bindTypes(new Relation($identifier, $settings))` — создать связь;
- `unbindTypes($identifier)` — удалить связь типов.

## Пример

Сделайте смарт-процесс `$entityTypeId` дочерним типом для сделок и покажите список его элементов в карточке сделки.

```php
use Bitrix\Crm\Relation;
use Bitrix\Crm\RelationIdentifier;
use Bitrix\Crm\Service\Container;

$relationManager = Container::getInstance()->getRelationManager();
$identifier = new RelationIdentifier(\CCrmOwnerType::Deal, $entityTypeId);

if (!$relationManager->areTypesBound($identifier))
{
    $settings = (new Relation\Settings())->setIsChildrenListEnabled(true);
    $result = $relationManager->bindTypes(new Relation($identifier, $settings));
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

Проверка `areTypesBound()` делает повторный запуск безопасным. Без нее метод `bindTypes()` для уже связанных типов вернет ошибку.

## Антипаттерны

### ❌ Отдельная связь типов для контактов и компаний
**Почему плохо:** клиентские связи CRM создает сама по настройке типа, а лишняя связь типов дублирует механизм.
**Как надо:** включать `IS_CLIENT_ENABLED` вместо `bindTypes()`.

### ❌ `bindTypes()` без проверки существующей связи
**Почему плохо:** для уже связанных типов метод вернет ошибку, и сценарий остановится.
**Как надо:** проверять `areTypesBound()` перед вызовом.

### ❌ Удаление предопределенной связи CRM
**Почему плохо:** такие связи, как «контакт — сделка», удалить нельзя, и `unbindTypes()` вернет ошибку.
**Как надо:** проверять `isPredefined()` и не менять предопределенные связи.

## Чек-лист

- [ ] Перед `bindTypes()` вызывается `areTypesBound()`, и повторный запуск не падает?
- [ ] Первый аргумент `RelationIdentifier` — родительский тип, второй — дочерний?
- [ ] Для контактов и компаний включен `IS_CLIENT_ENABLED`, а не отдельная связь?
- [ ] Перед `unbindTypes()` проверяется `isPredefined()`?
- [ ] Ошибка `bindTypes()` проверяется через `isSuccess()` и `getErrorMessages()`?

## Связанные разделы

- @docs/modules/crm/relations/smart-process-parent.md — привязка элемента к родителю.
- @docs/modules/crm/relations/relation-types.md — виды связей.
- @docs/modules/crm/smart-processes/create-type.md — создание типа.
