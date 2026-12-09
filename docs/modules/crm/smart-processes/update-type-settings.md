---
title: "Изменение настроек типа и направлений"
description: "canUpdate и isTypeSettingsRestricted, ограничения save при выключении возможностей, сохранение данных и добавление направления через createCategory."
ai_summary: "Настройки меняют через getTypeByEntityTypeId, изменение полей и save. Нельзя изменить entityTypeId, отключить направления при нескольких и корзину с элементами. Отключение возможности не удаляет данные."
tags: [bitrix, crm, smart-process, settings, category]
---

# Изменение настроек типа и направлений

## Описание

Получите объект через `Container::getTypeByEntityTypeId()`, измените нужные поля и вызовите `save()`. Фабрика типа хранит ссылку на этот же объект, поэтому после сохранения фабрика в том же хите использует новые настройки.

Изменять настройки типа может администратор CRM или пользователь с правами администратора на этот тип. Метод `dynamicType()->canUpdate($entityTypeId)` возвращает `false` для служебных типов счетов и документов, а также для типа, заблокированного ограничениями тарифа. Метод `isTypeSettingsRestricted($entityTypeId)` возвращает `true`, если тариф запрещает менять настройки.

ORM-класс отклоняет некоторые изменения и возвращает ошибку в результате `save()`:

- `ENTITY_TYPE_ID` изменить нельзя;
- направления нельзя выключить, если у типа их больше одного;
- корзину нельзя выключить, пока в ней есть элементы этого типа.

Не меняйте поле `NAME` существующего типа: интерфейс CRM не передает его при изменении, а от имени зависят имена ORM-классов элементов типа.

Отключение возможности не удаляет данные. Отключение дат не очищает их значения, а фабрика перестает включать поля в описания. Отключение стадий не удаляет справочник и сохраненные `STAGE_ID`. Отключение направлений сохраняет единственное направление и привязки элементов.

## Границы

- Покрывает: изменение настроек через `getTypeByEntityTypeId()` и `save()`, проверки `canUpdate()`, `isTypeSettingsRestricted()`, добавление направления через `createCategory()`.
- Не покрывает: перечень доступных настроек и создание нового типа.
- Смежное — `@docs/modules/crm/smart-processes/type-settings.md`; `@docs/modules/crm/stages/read-categories.md`.

## Как выбрать

- Меняете состав полей — правьте настройки и вызывайте `save()`, сохраненные данные при этом остаются.
- Нужно удалить значения — отдельное действие: отключение возможности данные не удаляет.
- Добавляете направление — проверьте `isCategoriesEnabled()` и отсутствие дубля в `getCategories()`.

## Параметры

- `dynamicType()->canUpdate($entityTypeId)` — право изменить настройки;
- `isTypeSettingsRestricted($entityTypeId)` — ограничение тарифа;
- `setIsLinkWithProductsEnabled(true)` — включение товаров;
- `setIsRecyclebinEnabled(true)` — включение корзины;
- `createCategory($data)` и `save()` — новое направление.

## Пример

Включите товарные позиции и корзину для типа `$entityTypeId` от имени пользователя `$userId`.

```php
use Bitrix\Crm\Restriction\RestrictionManager;
use Bitrix\Crm\Service\Container;

$container = Container::getInstance();
$permissions = $container->getUserPermissions($userId);
if (!$permissions->dynamicType()->canUpdate($entityTypeId))
{
    throw new \RuntimeException('Нет права изменить смарт-процесс');
}

$restriction = RestrictionManager::getDynamicTypesLimitRestriction();
if ($restriction->isTypeSettingsRestricted($entityTypeId))
{
    throw new \RuntimeException('Настройки смарт-процесса недоступны на текущем тарифе');
}

$type = $container->getTypeByEntityTypeId($entityTypeId);
if ($type === null)
{
    throw new \RuntimeException('Смарт-процесс не найден');
}

$type->setIsLinkWithProductsEnabled(true);
$type->setIsRecyclebinEnabled(true);

$result = $type->save();
if (!$result->isSuccess())
{
    throw new \RuntimeException(implode('; ', $result->getErrorMessages()));
}
```

Добавление направления:

```php
$factory = $container->getFactory($entityTypeId);
if ($factory === null || !$factory->isCategoriesEnabled())
{
    throw new \RuntimeException('Направления для типа недоступны');
}

$category = $factory->createCategory(['NAME' => 'Ремонт']);
if (!$container->getUserPermissions($userId)->category()->canAdd($category))
{
    throw new \RuntimeException('Нет права добавить направление');
}

$result = $category->save();
$categoryId = $category->getId();
```

## Антипаттерны

### ❌ Работа с уже полученной фабрикой после изменения настроек
**Почему плохо:** новые операции могут использовать старую коллекцию полей и не увидеть изменения.
**Как надо:** в новом запросе получать фабрику заново, а в текущем вызывать `clearFieldsCollectionCache()` перед созданием операций.

### ❌ Повторное добавление направления с тем же названием
**Почему плохо:** метод не проверяет дубли, поэтому появится второе направление.
**Как надо:** проверять названия в списке `getCategories()`.

### ❌ Выключение возможности в расчете на удаление данных
**Почему плохо:** отключение сохраняет значения в таблице, и при повторном включении они снова станут доступны.
**Как надо:** удалять данные отдельным действием, если это требуется задаче.

## Чек-лист

- [ ] Право проверено через `dynamicType()->canUpdate($entityTypeId)`?
- [ ] Ограничение тарифа проверено через `isTypeSettingsRestricted()`?
- [ ] Поле `NAME` существующего типа не меняется?
- [ ] После `save()` фабрика пересоздана или вызван `clearFieldsCollectionCache()`?
- [ ] Новое направление проверено на дубль в `getCategories()`?

## Связанные разделы

- @docs/modules/crm/smart-processes/type-settings.md — список настроек.
- @docs/modules/crm/stages/read-categories.md — чтение направлений.
- @docs/modules/crm/smart-processes/create-type.md — создание типа.
