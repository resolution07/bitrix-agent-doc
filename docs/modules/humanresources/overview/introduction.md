---
title: "Введение в модуль humanresources"
description: "Назначение API модуля Управление персоналом: объекты структуры компании, подключение модуля и первый запрос узла через NodeService."
ai_summary: "Модуль humanresources доступен только в Битрикс24. Структура компании — дерево узлов типов DEPARTMENT и TEAM. Сервисы получают через Container, модуль подключают через Loader::includeModule."
tags: [bitrix, humanresources, bitrix24, structure, nodes, services]
---

# Введение в модуль humanresources

## Описание

Структура компании в Битрикс24 объединяет подразделения, команды и пользователей. Модуль Управление персоналом `humanresources` предоставляет API, чтобы найти нужную часть структуры, получить ее участников и роли, определить руководителей и подчиненных или прочитать настройки.

API сгруппирован в сервисы по типам задач. Контейнер `Bitrix\HumanResources\Public\Service\Container` возвращает нужный сервис, а сервис выполняет операцию со структурой компании. Модуль доступен только в Битрикс24, в продукте 1С-Битрикс: Управление сайтом он отсутствует.

Основные объекты:

- **Структура компании** — дерево подразделений и команд с корневым узлом.
- **Узел** — элемент структуры типа `DEPARTMENT` или `TEAM`.
- **Подразделение** — узел `DEPARTMENT`, административная иерархия.
- **Команда** — узел `TEAM`, рабочее объединение сотрудников.
- **Участник** — связь пользователя с узлом. Один пользователь может состоять в нескольких узлах.
- **Роль** — назначение участника внутри узла: руководитель, заместитель, сотрудник.

## Границы

- Покрывает: назначение модуля `humanresources`, объекты структуры компании, `Container` и первый запрос через `NodeService`.
- Не покрывает: выбор сервиса под задачу и связи объектов структуры.
- Смежное — `@docs/modules/humanresources/overview/service-selection.md`: выбор сервиса; `@docs/modules/humanresources/overview/object-model.md`: связи объектов.

## Как выбрать

- Нужны узлы и иерархия — `Container::getNodeService()`.
- Нужны связи пользователей с узлами — `Container::getNodeMemberService()`.

## Параметры

- `Loader::includeModule('humanresources')` — подключает модуль; возвращает `false`, если модуль недоступен.
- `Container::getNodeService()` — сервис чтения и поиска узлов.
- `NodeService::getById($nodeId)` — узел по внутреннему идентификатору; возвращает `Node` или `null`.
- `$node->name` — название узла.

## Пример

```php
use Bitrix\Main\Loader;

if (!Loader::includeModule('humanresources'))
{
    throw new \RuntimeException('Модуль humanresources не установлен');
}
```

```php
use Bitrix\HumanResources\Public\Service\Container;
use Bitrix\Main\Loader;

if (!Loader::includeModule('humanresources'))
{
    throw new \RuntimeException('Модуль humanresources не установлен');
}

$nodeService = Container::getNodeService();

// Внутренний идентификатор узла структуры компании
$nodeId = 42;
$node = $nodeService->getById($nodeId);

if ($node === null)
{
    throw new \RuntimeException('Узел не найден');
}

echo $node->name;
```

Не продолжайте выполнение сценария после неудачного подключения: классы и сервисы модуля в этом случае недоступны.

## Антипаттерны

### ❌ Обращение к внутренним классам модуля
```php
// ПЛОХО: класс вне документированного API
$repository = new \Bitrix\HumanResources\Internals\Repository\NodeRepository();
```
**Почему плохо:** внутренние классы не входят в документированный API и могут измениться без предупреждения.
**Как надо:** использовать сервисы `Bitrix\HumanResources\Public` и билдеры `Bitrix\HumanResources\Builder\Structure`.

### ❌ Работа с модулем без проверки результата подключения
**Почему плохо:** при отсутствии модуля обращение к `Container` завершится фатальной ошибкой.
**Как надо:** проверять результат `Loader::includeModule()` и прерывать сценарий.

## Исключения и legacy

- Внутренние классы `Bitrix\HumanResources\Internals\*` не используйте: они не входят в публичный API и меняются без предупреждения.

## Чек-лист

- [ ] `Loader::includeModule('humanresources')` проверен до `Container`?
- [ ] Неудачное подключение прерывает сценарий?
- [ ] Используются классы из `Public` и `Builder\Structure`, а не `Internals`?
- [ ] Результат `getById()` проверяется на `null`?

## Связанные разделы

- @docs/modules/humanresources/overview/object-model.md — связи объектов структуры.
- @docs/modules/humanresources/overview/service-selection.md — выбор сервиса или билдера.
- @docs/modules/humanresources/nodes/service-and-results.md — методы и результаты `NodeService`.
