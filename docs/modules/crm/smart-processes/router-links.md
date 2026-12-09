---
title: "Ссылки на список и карточку через роутер"
description: "Router CRM: getItemListUrlInCurrentView, getItemListUrl, getKanbanUrl и getItemDetailUrl вместо ручной сборки адресов вида /crm/type/<entityTypeId>/."
ai_summary: "Роутер строит адрес от корня раздела, в котором находится тип. Методы возвращают Uri или null. Ручной шаблон ссылки перестанет работать, если тип перенесут в другой раздел."
tags: [bitrix, crm, smart-process, router, url]
---

# Ссылки на список и карточку через роутер

## Описание

Роутер CRM строит адрес от корня раздела Битрикс24, в котором находится тип. Для типа в CRM корень — `/crm/`. Не собирайте адреса вручную по шаблону `/crm/type/<entityTypeId>/`: если тип перенесут в другой раздел, такая ссылка перестанет вести на тип.

Метод `Container::getRouter()` возвращает объект `Bitrix\Crm\Service\Router`. Адреса списка и карточки строят четыре метода роутера. Каждый возвращает объект `Bitrix\Main\Web\Uri` или `null`, если адрес построить нельзя.

- `getItemListUrlInCurrentView($entityTypeId, $categoryId)` — список элементов в представлении, которое пользователь выбрал последним;
- `getItemListUrl($entityTypeId, $categoryId)` — список элементов в виде таблицы;
- `getKanbanUrl($entityTypeId, $categoryId)` — канбан по стадиям;
- `getItemDetailUrl($entityTypeId, $id, $categoryId)` — карточка элемента или форма нового элемента при `$id`, равном нулю.

Аргумент `$categoryId` необязателен. Передайте его, если нужен адрес конкретного направления. Метод `getItemDetailUrl()` уже используется при подготовке карточек разных типов.

## Границы

- Покрывает: `Container::getRouter()` и методы `getItemListUrlInCurrentView()`, `getItemListUrl()`, `getKanbanUrl()`, `getItemDetailUrl()`.
- Не покрывает: чтение элементов и различие идентификаторов типа.
- Смежное — `@docs/modules/crm/items/get-items.md`; `@docs/modules/crm/smart-processes/type-vs-item.md`.

## Как выбрать

- Нужен список в последнем представлении пользователя — `getItemListUrlInCurrentView()`.
- Нужен табличный список — `getItemListUrl()`, нужен канбан — `getKanbanUrl()`.
- Нужна карточка или форма создания — `getItemDetailUrl()`, для формы `$id` равен нулю.

## Параметры

- `getRouter()` — объект роутера;
- `getItemListUrlInCurrentView($entityTypeId, $categoryId = null)` — список в текущем представлении;
- `getItemListUrl($entityTypeId, $categoryId = null)` — табличный список;
- `getKanbanUrl($entityTypeId, $categoryId = null)` — канбан;
- `getItemDetailUrl($entityTypeId, $id, $categoryId = null)` — карточка или форма создания.

## Пример

Получите ссылки на список заявок смарт-процесса `$entityTypeId` и на карточку заявки `$itemId` для вывода в интерфейсе модуля.

```php
use Bitrix\Crm\Service\Container;

$router = Container::getInstance()->getRouter();

$listUrl = $router->getItemListUrlInCurrentView($entityTypeId);
$detailUrl = $router->getItemDetailUrl($entityTypeId, $itemId);

$links = [
    'list' => $listUrl === null ? null : (string)$listUrl,
    'detail' => $detailUrl === null ? null : (string)$detailUrl,
];
```

Массив `$links` содержит адрес списка и адрес карточки либо `null`. Перед выводом в HTML экранируйте значения.

## Антипаттерны

### ❌ Ручная сборка `/crm/type/<entityTypeId>/`
**Почему плохо:** шаблон привязан к текущему разделу и перестанет работать, если тип перенесут.
**Как надо:** получать адреса методами роутера.

### ❌ Использование результата роутера без проверки на `null`
**Почему плохо:** методы возвращают `null`, если адрес построить нельзя, и приведение к строке даст пустую ссылку.
**Как надо:** проверять результат и передавать `null` в интерфейс явно.

### ❌ Передача ID записи типа вместо `entityTypeId`
**Почему плохо:** роутер ожидает идентификатор типа, поэтому ссылка укажет на другой раздел или не построится.
**Как надо:** передавать `entityTypeId` из настроек модуля.

## Чек-лист

- [ ] Ссылки строятся методами роутера, а не шаблоном `/crm/type/<entityTypeId>/`?
- [ ] Результат каждого метода проверяется на `null`?
- [ ] В методы передается `entityTypeId`, а не ID записи типа?
- [ ] Значения `Uri` экранируются при выводе в HTML?
- [ ] Для конкретного направления передан `$categoryId`?

## Связанные разделы

- @docs/modules/crm/items/get-items.md — карточки разных типов.
- @docs/modules/crm/smart-processes/type-vs-item.md — идентификаторы типа.
- @docs/modules/crm/smart-processes/dynamic-items.md — элементы смарт-процесса.
