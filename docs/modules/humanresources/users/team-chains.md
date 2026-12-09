---
title: "Цепочки команд пользователя"
description: "Метод getTeamChainsByUserId: направление сортировки ROOT и CHILD, структура результата list<NodeCollection> и обход цепочек."
ai_summary: "getTeamChainsByUserId возвращает список цепочек команд пользователя. orderDirection: ROOT — от текущей команды к корню, CHILD — от корня к текущей. Для идентификатора меньше или равного нулю результат пуст."
tags: [bitrix, humanresources, users, teams, chains, direction]
---

# Цепочки команд пользователя

## Описание

Получите цепочки команд, если порядок уровней влияет на навигацию, выбор вышестоящей команды или отображение пути. Каждая цепочка сохраняет место команды пользователя среди родительских команд и путь до корня.

Метод сервиса пользователей команд `getTeamChainsByUserId()` принимает идентификатор пользователя и направление сортировки `$orderDirection`. Результат имеет тип `list<NodeCollection>`: каждый элемент содержит одну цепочку узлов.

Параметр `$orderDirection` принимает значения перечисления `Bitrix\HumanResources\Enum\Direction`:

- `ROOT` — от текущей команды к корню, значение по умолчанию;
- `CHILD` — от корня к текущей команде.

Чтобы вывести каждую цепочку от корня к текущей команде, передайте `Direction::CHILD`. Если идентификатор пользователя меньше или равен нулю, метод возвращает пустой массив.

## Границы

- Покрывает: `getTeamChainsByUserId()` — список `list<NodeCollection>`, направление `Direction::ROOT` и `Direction::CHILD`.
- Не покрывает: проверку ролей в командах и получение управляемых узлов.
- Управляемые узлы — `@docs/modules/humanresources/users/roles-and-nodes.md`; выбор сервиса — `@docs/modules/humanresources/users/services.md`.

## Как выбрать

- Путь выводится от текущей команды к корню — `Direction::ROOT`.
- Путь выводится от корня к текущей команде — `Direction::CHILD`.

## Параметры

- `userId` — идентификатор пользователя.
- `orderDirection` — `Direction::ROOT` или `Direction::CHILD`.
- Результат — `list<NodeCollection>`; каждый узел содержит `name`, `id` и другие свойства `Node`.

## Пример

```php
use Bitrix\HumanResources\Enum\Direction;
use Bitrix\HumanResources\Public\Service\Container;

// Идентификатор пользователя
$userId = 25;

$teamUserService = Container::getUserTeamService();
$chains = $teamUserService->getTeamChainsByUserId(
    userId: $userId,
    orderDirection: Direction::CHILD,
);

foreach ($chains as $chain)
{
    foreach ($chain as $team)
    {
        echo $team->name . PHP_EOL;
    }
}
```

## Антипаттерны

### ❌ Ожидание одной цепочки
```php
// ПЛОХО: пользователь может состоять в нескольких командах
$chain = $teamUserService->getTeamChainsByUserId(userId: 25);
echo $chain->getFirst()->name;
```
**Почему плохо:** метод возвращает список цепочек, а не одну коллекцию; обращение к методу коллекции у массива приведет к ошибке.
**Как надо:** перебирать `$chains` и каждую `NodeCollection` отдельно.

### ❌ Вывод пути без учета направления
**Почему плохо:** при `Direction::ROOT` цепочка начинается с текущей команды, и путь отображается в обратном порядке.
**Как надо:** передавать `Direction::CHILD` для отображения от корня.

### ❌ Обработка пустого результата как ошибки
**Почему плохо:** пустой массив означает отсутствие команд или некорректный идентификатор, а не сбой.
**Как надо:** валидировать `userId` и проверять массив на пустоту.

## Чек-лист

- [ ] Перебирается ли результат как список цепочек, а не как одна коллекция?
- [ ] Передается ли `Direction::CHILD`, если путь выводится от корня?
- [ ] Валидируется ли `userId` до вызова, учитывая пустой результат для неположительных значений?
- [ ] Сохраняется ли порядок уровней при выводе навигации?

## Связанные разделы

- @docs/modules/humanresources/users/roles-and-nodes.md — управляемые узлы.
- @docs/modules/humanresources/users/services.md — выбор сервиса команд.
