---
title: "NodeService: методы и типы результатов"
description: "Выбор метода NodeService по задаче, свойства объекта Node, методы NodeCollection и проверка типа результата."
ai_summary: "NodeService возвращает Node, null, NodeCollection или массив идентификаторов. Объект Node содержит id, name, type, structureId, parentId и другие свойства. Коллекция поддерживает empty(), count(), getIds(), getItemById()."
tags: [bitrix, humanresources, nodes, nodeservice, reference]
---

# NodeService: методы и типы результатов

## Описание

Узел — это подразделение или команда в структуре компании. Сервис `Bitrix\HumanResources\Public\Service\NodeService` находит узел по известному идентификатору, получает подразделения и команды пользователя или проходит по нужной части дерева. API работает с данными в режиме чтения.

Метод выбирают по исходным данным и ожидаемому результату:

| Задача | Метод |
|---|---|
| Получить узел по внутреннему идентификатору | `getById()` |
| Получить узел по коду доступа | `getByAccessCode()` |
| Начать обход структуры от корня | `getRootNode()` |
| Получить страницу узлов структуры | `findAll()` |
| Получить узлы по набору идентификаторов | `findAllByIds()` |
| Получить узлы по кодам доступа | `findAllByAccessCodes()` |
| Найти узлы по названию | `findAllByName()` |
| Найти узлы по внешнему идентификатору | `findAllByXmlId()` |
| Получить подразделения или команды пользователя | `findAllByMemberEntityId()` |
| Подняться к родительским узлам | `findParentsByNodeId()` |
| Спуститься к дочерним узлам | `findChildrenByNodeIds()` |
| Преобразовать коды доступа в идентификаторы | `getNodeIdsByAccessCodes()` |

Методы возвращают объект `Node`, `null` при отсутствии узла или ограниченном доступе, коллекцию `NodeCollection` либо массив идентификаторов.

## Границы

- Покрывает: методы `NodeService`, свойства объекта `Node`, методы `NodeCollection` и проверку типа результата.
- Не покрывает: параметры фильтров и обработку исключений сервиса.
- Смежное — `@docs/modules/humanresources/nodes/configure-query.md`: параметры выборки; `@docs/modules/humanresources/nodes/errors.md`: проверка результата и исключения.

## Как выбрать

- Нужен узел по идентификатору — `getById()`.
- Нужен узел по коду доступа — `getByAccessCode()`.
- Нужен обход от корня — `getRootNode()`.
- Нужна страница или набор узлов — `findAll()`, `findAllByIds()`.
- Нужны узлы пользователя — `findAllByMemberEntityId()`.

## Параметры

Свойства объекта `Bitrix\HumanResources\Item\Node`:

| Свойство | Тип | Описание |
|---|---|---|
| `id` | `?int` | Идентификатор узла |
| `name` | `?string` | Название |
| `type` | `?NodeEntityType` | `DEPARTMENT` или `TEAM` |
| `structureId` | `?int` | Идентификатор структуры |
| `parentId` | `?int` | Идентификатор родительского узла |
| `accessCode` | `?string` | Код доступа |
| `xmlId` | `?string` | Внешний идентификатор |
| `active` | `?bool` | Собственный признак активности |
| `globalActive` | `?bool` | Активность с учетом родителей |
| `sort` | `?int` | Значение сортировки |
| `description` | `?string` | Описание |
| `colorName` | `?string` | Название цвета узла |
| `createdBy` | `?int` | Кто создал узел |
| `createdAt`, `updatedAt` | `?DateTime` | Даты создания и изменения |
| `depth` | `?int` | Глубина; при `needDepth: true` загружается сразу |

Методы коллекции: `empty()`, `count()`, `getIds()`, `getItemById()`. Методы `isDepartment()` и `isTeam()` проверяют тип узла.

## Пример

```php
if (!\Bitrix\Main\Loader::includeModule('humanresources'))
{
    throw new \RuntimeException('Модуль humanresources недоступен');
}

$nodeService = \Bitrix\HumanResources\Public\Service\Container::getNodeService();
```

```php
$node = $nodeService->getById(15);
if ($node === null)
{
    throw new \RuntimeException('Узел не найден');
}

if ($node->isDepartment())
{
    echo 'Узел является подразделением';
}
```

```php
// Идентификатор узла, который нужно найти в коллекции
$nodeId = 15;
$nodes = $nodeService->findAllByIds(nodeIds: [$nodeId]);

$node = $nodes->getItemById($nodeId);
if ($node === null)
{
    echo 'Узел не найден в коллекции';
}
```

## Антипаттерны

### ❌ Вызов методов коллекции у результата одиночного метода
**Почему плохо:** `getById()` и `getByAccessCode()` возвращают `Node` или `null`, методов `empty()` и `count()` у них нет.
**Как надо:** проверять `null`, а коллекционные методы применять только к `NodeCollection`.

### ❌ Использование `depth` без `needDepth`
**Почему плохо:** свойство загружается отложенно при первом обращении, что создает дополнительный запрос в неожиданном месте.
**Как надо:** передавать `needDepth: true`, если глубина нужна сразу.

## Чек-лист

- [ ] Для одиночного метода проверяется `null`, а не методы коллекции?
- [ ] `needDepth: true` передан, если нужна глубина?
- [ ] `empty()`, `count()`, `getIds()` вызываются только у `NodeCollection`?
- [ ] `isDepartment()` или `isTeam()` используются для проверки типа?
- [ ] Идентификаторы выбираются через `getIds()`, а не перебором?

## Связанные разделы

- @docs/modules/humanresources/nodes/configure-query.md — параметры выборки.
- @docs/modules/humanresources/nodes/errors.md — проверка результата и исключения.
- @docs/modules/humanresources/members/service.md — переход к участникам узла.
