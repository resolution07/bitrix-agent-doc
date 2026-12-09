---
title: "Родитель элемента смарт-процесса"
description: "Поле PARENT_ID_<entityTypeId>: проверка связи типов через areTypesBound, привязка родителя и отвязка записью нуля."
ai_summary: "Родителя хранит поле PARENT_ID_<entityTypeId родителя> элемента-потомка. Новый ID заменяет прежнюю привязку к родителю этого типа. Перед записью проверяют, что типы связаны методом areTypesBound."
tags: [bitrix, crm, smart-process, relations, parent]
---

# Родитель элемента смарт-процесса

## Описание

Родителя элемента смарт-процесса хранит поле `PARENT_ID_<entityTypeId родителя>` элемента-потомка. Имя поля возвращает метод `ParentFieldManager::getParentFieldName($parentEntityTypeId)`. У потомка может быть только один родитель каждого типа. Новый ID заменяет прежнюю привязку к родителю этого типа.

Перед записью проверьте, что типы связаны. Метод `areTypesBound(new RelationIdentifier($parentEntityTypeId, $childEntityTypeId))` объекта `RelationManager` возвращает `true`, если связь типов существует. Первым аргументом `RelationIdentifier` передайте тип родителя, вторым — тип потомка.

Чтобы найти элементы по родителю, используйте фильтр `=PARENT_ID_<entityTypeId родителя>`. Поле появляется у смарт-процесса только после связи его типа со сделками, поэтому перед выборкой проверьте связь типов. Родителя можно задать и при создании элемента.

## Границы

- Покрывает: `PARENT_ID_<entityTypeId>`, `getParentFieldName()`, `areTypesBound()`, привязку и отвязку записью `0`.
- Не покрывает: виды связей и связывание типов.
- Смежное — `@docs/modules/crm/smart-processes/bind-types.md`: связывание типов; `@docs/modules/crm/relations/relation-types.md`: виды связей.

## Как выбрать

- Если родитель известен при создании — задавать `PARENT_ID_*` сразу; иначе — операцией изменения.
- Если родитель больше не нужен — записывать `0`, а не удалять элемент.

## Параметры

- `ParentFieldManager::getParentFieldName($parentEntityTypeId)` — имя поля;
- `areTypesBound($relationIdentifier)` — существует ли связь типов;
- `$item->set($parentField, $parentId)` — привязка;
- `$item->set($parentField, 0)` — отвязка.

## Пример

Привяжите элемент `$itemId` смарт-процесса `$entityTypeId` к сделке с ID `123` от имени пользователя `$userId`.

```php
$container = \Bitrix\Crm\Service\Container::getInstance();
$relation = new \Bitrix\Crm\RelationIdentifier(\CCrmOwnerType::Deal, $entityTypeId);
if (!$container->getRelationManager()->areTypesBound($relation))
{
    throw new \RuntimeException('Смарт-процесс не связан со сделками');
}

$itemFactory = $container->getFactory($entityTypeId);
if ($itemFactory === null)
{
    throw new \RuntimeException('Смарт-процесс не найден');
}

$item = $itemFactory->getItem($itemId);
if ($item === null)
{
    throw new \RuntimeException('Элемент смарт-процесса не найден');
}

$parentField = \Bitrix\Crm\Service\ParentFieldManager::getParentFieldName(\CCrmOwnerType::Deal);
if ((int)$item->get($parentField) !== 123)
{
    $item->set($parentField, 123);

    $context = (new \Bitrix\Crm\Service\Context())->setUserId($userId);
    $result = $itemFactory->getUpdateOperation($item, $context)->launch();
    if (!$result->isSuccess())
    {
        throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
    }
}
```

После успешного `launch()` элемент попадет в выборку с фильтром `=PARENT_ID_2`. Если элемент был привязан к другой сделке, прежняя привязка удалена. Операция отклонит изменение, если пользователь не может читать сделку.

Чтобы отвязать родителя, запишите `0` в поле `PARENT_ID_<entityTypeId>` и запустите операцию изменения потомка.

## Антипаттерны

### ❌ Запись `PARENT_ID_*` без проверки связи типов
**Почему плохо:** если типы не связаны, поля в модели элемента нет, и привязка не сохранится.
**Как надо:** проверять `areTypesBound()` и при необходимости связывать типы методом `bindTypes()`.

### ❌ Создание отдельного поля вместо `PARENT_ID_*`
**Почему плохо:** имя поля определяется типом родителя, а собственная колонка не участвует в механизме связей и не попала бы в выборки.
**Как надо:** получать имя через `ParentFieldManager::getParentFieldName()`.

## Чек-лист

- [ ] Связь типов проверена через `areTypesBound()` до записи?
- [ ] Имя поля получено через `ParentFieldManager::getParentFieldName()`?
- [ ] Первым аргументом `RelationIdentifier` передан тип родителя?
- [ ] Изменение сохранено операцией изменения с контекстом пользователя?
- [ ] Для отвязки в поле записан `0`?

## Связанные разделы

- @docs/modules/crm/smart-processes/bind-types.md — связывание типов.
- @docs/modules/crm/relations/relation-types.md — виды связей.
- @docs/modules/crm/smart-processes/dynamic-items.md — создание элемента смарт-процесса.
