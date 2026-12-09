---
title: "Стандартные провайдеры: обзор"
description: "Стандартные провайдеры ui.entity-selector: user, department, project, meta-user, im-chat, im-bot и im-recent, подключение модулей и проверка."
ai_summary: "Bitrix Framework регистрирует провайдеры для пользователей, отделов, проектов, чатов и чат-ботов. Идентификатор провайдера передают в entities[].id, параметры — в EntityOptions.options. Модуль socialnetwork, intranet или im должен быть установлен, иначе isAvailable() вернет false. Собственный провайдер нужен только для типа объекта, которого нет среди стандартных."
tags: [bitrix, ui, entity-selector, providers, user, department, project]
---

# Стандартные провайдеры: обзор

## Описание

Bitrix Framework регистрирует стандартные провайдеры данных для пользователей, отделов, проектов, чатов и чат-ботов. Чтобы использовать такой тип объекта в `Dialog` или `TagSelector`, подключите модуль, который его регистрирует.

В JavaScript передавайте идентификатор стандартного провайдера в поле `entities[].id`. Параметры провайдера передавайте в `EntityOptions.options`.

Если нужного типа объекта нет среди стандартных, зарегистрируйте собственный провайдер данных.

## Границы

- Покрывает: список стандартных провайдеров — `user`, `department`, `project`, `project-access-codes`, `meta-user`, `im-chat`, `im-bot`, `im-recent` и их модули.
- Не покрывает: параметры конкретных провайдеров и создание собственного провайдера.
- Смежное — `@docs/ui/entity-selector/standard-providers-user.md`: провайдер `user`.
- Смежное — `@docs/ui/entity-selector/data-providers.md`: собственный провайдер.

## Как выбрать

- Если тип объекта есть среди стандартных — используйте его `entityId` и `options`.
- Если нужного типа нет — регистрируйте собственный провайдер.

## Параметры

| `entityId` | Провайдер | Модуль |
| --- | --- | --- |
| `user` | `Bitrix\Socialnetwork\Integration\UI\EntitySelector\UserProvider` | `socialnetwork` |
| `department` | `Bitrix\Intranet\Integration\UI\EntitySelector\DepartmentProvider` | `intranet`, `socialnetwork`, `iblock` |
| `project` | `Bitrix\Socialnetwork\Integration\UI\EntitySelector\ProjectProvider` | `socialnetwork` |
| `project-access-codes` | `Bitrix\Socialnetwork\Integration\UI\EntitySelector\ProjectAccessCodesProvider` | `socialnetwork` |
| `meta-user` | `Bitrix\Socialnetwork\Integration\UI\EntitySelector\MetaUserProvider` | `socialnetwork` |
| `im-chat` | `Bitrix\Im\Integration\UI\EntitySelector\ChatProvider` | `im` |
| `im-bot` | `Bitrix\Im\Integration\UI\EntitySelector\BotProvider` | `im` |
| `im-recent` | `Bitrix\Im\Integration\UI\EntitySelector\RecentChatProvider` | `im` |

## Пример

```js
import { Dialog } from 'ui.entity-selector';

const dialog = new Dialog({
    targetNode: button,
    enableSearch: true,
    context: 'MY_MODULE_RESPONSIBLE',
    entities: [
        {
            id: 'user',
            dynamicLoad: true,
            dynamicSearch: true,
        },
    ],
});
```

Модуль, который регистрирует нужный провайдер, должен быть установлен. Без установленного модуля метод `isAvailable()` вернет `false`, и диалог не покажет элементы этого типа.

Для стандартных провайдеров флаги `dynamicLoad` и `dynamicSearch` можно передавать в конкретном диалоге явно. Явная передача фиксирует сценарий в коде и не зависит от глобальных настроек типа объекта.

### Если элементы не отображаются

- в `entities[].id` передан правильный `entityId`;
- установлен модуль, который регистрирует провайдер;
- текущему пользователю доступны элементы этого типа;
- фильтры в `options` не исключают все элементы;
- для чатов явно передан `searchableChatTypes`.

## Антипаттерны

### ❌ Регистрация собственного провайдера для стандартного типа
```php
// ПЛОХО: тип user уже зарегистрирован фреймворком
'entityId' => 'user',
```
**Почему плохо:** дублирующая регистрация конфликтует со стандартным провайдером и усложняет поддержку.
**Как надо:** использовать `entityId` стандартного провайдера и передавать параметры в `options`.

### ❌ Работа без установленного модуля

```js
entities: [{ id: 'im-chat' }]
```
**Почему плохо:** провайдер недоступен, `isAvailable()` возвращает `false`, и диалог остается пустым.
**Как надо:** проверять зависимость модуля до включения типа объекта в сценарий.

## Чек-лист

- [ ] `entities[].id` совпадает с `entityId` из таблицы провайдеров?
- [ ] Модуль, который регистрирует провайдер, установлен?
- [ ] Для чатов явно передан `searchableChatTypes`?
- [ ] Собственный провайдер не регистрируется для стандартного типа?

## Связанные разделы

- @docs/ui/entity-selector/standard-providers-user.md — провайдер `user`.
- @docs/ui/entity-selector/standard-providers-department.md — провайдер `department`.
- @docs/ui/entity-selector/standard-providers-project.md — провайдер `project`.
- @docs/ui/entity-selector/data-providers.md — собственный провайдер.
