---
title: "Параметры действия контроллера"
description: "Как аргументы метода-действия связываются с запросом: обязательные и необязательные параметры, CurrentUser, JsonPayload и PageNavigation."
ai_summary: "Аргументы действий формируются из запроса по имени и типу. Отсутствие обязательного параметра дает ошибку Could not find value for parameter, несовпадение типа — Invalid value to match with parameter. CurrentUser, JsonPayload и PageNavigation подставляются автоматически."
tags: [bitrix, controllers, request, currentuser, json, pagination]
---

# Параметры действия контроллера

## Описание

Аргументы методов с суффиксом `Action` формируются из запроса по имени и типу. Правила простые: если обязательный параметр отсутствует, система вернет ошибку `Could not find value for parameter`; если у параметра есть значение по умолчанию, действие использует это значение; если тип значения не совпадает с типом аргумента, система вернет ошибку `Invalid value to match with parameter`.

Чтобы получить текущего пользователя, добавьте аргумент `Bitrix\Main\Engine\CurrentUser` в сигнатуру метода-действия. Проверка `empty($user->getId())` понадобится только если вы отключите стандартный фильтр `Authentication`: иначе он остановит запрос до вызова действия.

Чтобы получить данные из тела запроса с `Content-Type: application/json`, добавьте аргумент `Bitrix\Main\Engine\JsonPayload`. В AJAX-вызове такие данные передаются в параметре `json`.

Чтобы получить постраничную навигацию, добавьте аргумент `Bitrix\Main\UI\PageNavigation` и передайте навигацию в поле `navigation` с ключами `page` и `size`. Размер страницы применяется, если значение входит в разрешенный диапазон от `1` до `50`.

Эти три класса поддерживаются встроенным автоварингом — регистрировать их не нужно.

## Границы

- Покрывает: связывание аргументов действия с запросом по имени и типу, `CurrentUser`, `JsonPayload`, `PageNavigation`, поля `data`, `json`, `navigation`.
- Не покрывает: DTO с валидацией и правила автоваринга собственных классов.
- Смежное — `@docs/framework/controllers/request-dto.md`, `@docs/framework/controllers/autowiring.md`.

## Как выбрать

- Нужен текущий пользователь — аргумент `CurrentUser`, проверка только при отключенном `Authentication`.
- Данные приходят в JSON-теле — аргумент `JsonPayload` и поле `json`.
- Нужна постраничность — аргумент `PageNavigation` и поле `navigation`.

## Параметры

- `CurrentUser` — текущий пользователь, метод `getId()`.
- `JsonPayload` — тело JSON-запроса, метод `getDataList()->get('key')`.
- `PageNavigation` — методы `getCurrentPage()`, `getPageSize()`, `getLimit()`, `getOffset()`.
- `data` / `json` / `navigation` — соответствующие поля в `BX.ajax.runAction()`.

## Пример

```php
public function currentUserAction(\Bitrix\Main\Engine\CurrentUser $user): ?array
{
    if (empty($user->getId()))
    {
        $this->addError(new \Bitrix\Main\Error('Need authenticated'));

        return null;
    }

    return [
        'userId' => $user->getId(),
    ];
}
```

```php
public function jsonAction(\Bitrix\Main\Engine\JsonPayload $json): array
{
    return [
        'name' => $json->getDataList()->get('name'),
        'type' => $json->getDataList()->get('type'),
    ];
}
```

## Антипаттерны

### ❌ Чтение `$_POST` внутри действия
**Почему плохо:** обходит связывание аргументов и типизацию, поэтому ошибки типов и отсутствующие параметры не обрабатываются системой.
**Как надо:** объявлять параметры действия с нужными типами и значениями по умолчанию.

### ❌ Проверка авторизации только внутри метода при включенном `Authentication`
**Почему плохо:** дублирование проверки, которая уже выполнена фильтром, и лишний код.
**Как надо:** полагаться на фильтр, а внутреннюю проверку оставлять для случаев, когда фильтр отключен.

## Чек-лист

- [ ] Параметры объявлены в сигнатуре действия, а не читаются из `$_POST`?
- [ ] У необязательных параметров заданы значения по умолчанию?
- [ ] Проверка `empty($user->getId())` есть только там, где отключен `Authentication`?
- [ ] Размер страницы `PageNavigation` попадает в диапазон от `1` до `50`?
- [ ] Данные JSON читаются через `getDataList()->get()`, а не из `$_POST`?

## Связанные разделы

- @docs/framework/controllers/request-dto.md — DTO и валидация входных данных.
- @docs/framework/controllers/autowiring.md — автоваринг собственных классов.
- @docs/framework/filters/filters-overview.md — фильтры по умолчанию.
