---
title: "Провайдеры данных: регистрация и связь с JavaScript"
description: "Провайдер данных ui.entity-selector: регистрация entityId в настройках модуля, глобальные настройки типа объекта и связь JS-параметров с PHP."
ai_summary: "Провайдер данных — PHP-класс, который загружает элементы для Dialog с сервера. Тип объекта регистрируют в настройках модуля в ключе ui.entity-selector: entityId, moduleId и className. Глобальные настройки задают в config.php расширения в settings.entities, где JS читает id и options. dynamicLoad вызывает fillDialog(), dynamicSearch — doSearch()."
tags: [bitrix, ui, entity-selector, providers, php, javascript]
---

# Провайдеры данных: регистрация и связь с JavaScript

## Описание

Провайдер данных — PHP-класс, который загружает элементы для `Dialog` с сервера. Провайдер нужен, когда список нельзя передать локально в `items`: данные зависят от прав пользователя, поисковой строки, выбранного контекста или внешнего хранилища.

Провайдер может заполнить диалог элементами и вкладками, выполнить поиск, вернуть заранее выбранные элементы и загрузить дочерние элементы древовидной структуры.

Для пользователей, отделов, проектов, чатов и чат-ботов провайдер уже зарегистрирован. Собственный провайдер нужен для типа объекта, которого нет среди стандартных.

## Границы

- Покрывает: регистрацию провайдера в `ui.entity-selector` — `entities[].entityId`, `provider.moduleId`, `provider.className`, `extensions` и `settings.entities`.
- Не покрывает: код провайдера, фильтры и стандартные провайдеры.
- Смежное — `@docs/ui/entity-selector/data-providers-provider.md`: создание провайдера.
- Смежное — `@docs/ui/entity-selector/data-providers-filters.md`: фильтры типа объекта.

## Как выбрать

- Если список небольшой и известен на странице — передавайте локальные `items` без провайдера.
- Если данные зависят от прав или внешнего хранилища — регистрируйте собственный провайдер.
- Если подходит готовое поведение — используйте стандартный провайдер вместо своего.

## Параметры

| Путь в настройках | Тип | Обязательный | Назначение |
| --- | --- | --- | --- |
| `ui.entity-selector.value.entities[].entityId` | `string` | да | Идентификатор типа объекта для серверного поиска провайдера |
| `ui.entity-selector.value.entities[].provider.moduleId` | `string` | да | Модуль, в котором находится класс провайдера |
| `ui.entity-selector.value.entities[].provider.className` | `string` | да | Полное имя PHP-класса провайдера |
| `ui.entity-selector.value.extensions` | `string[]` | нет | JavaScript-расширения с глобальными настройками типа |
| `ui.entity-selector.readonly` | `boolean` | нет | Защищает настройку от изменения после регистрации |

## Пример

```php
<?php

return [
    'ui.entity-selector' => [
        'value' => [
            'entities' => [
                [
                    'entityId' => 'project',
                    'provider' => [
                        'moduleId' => 'my.module',
                        'className' => \My\Module\Integration\UI\EntitySelector\ProjectProvider::class,
                    ],
                ],
            ],
            'extensions' => [
                'my.module.entity-selector',
            ],
        ],
        'readonly' => true,
    ],
];
```

Глобальные настройки типа объекта задаются в `config.php` JavaScript-расширения. Ключи `dynamicLoad`, `dynamicSearch` и остальные параметры передавайте внутри `options`: JavaScript-часть читает только `id` и `options`, остальные соседние ключи игнорирует.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

return [
    'settings' => [
        'entities' => [
            [
                'id' => 'project',
                'options' => [
                    'dynamicLoad' => true,
                    'dynamicSearch' => true,
                    'searchFields' => [
                        [
                            'name' => 'code',
                            'type' => 'string',
                        ],
                    ],
                    'itemOptions' => [
                        'default' => [
                            'avatar' => '/local/images/project.svg',
                            'link' => '/projects/#id#/',
                        ],
                    ],
                    'tagOptions' => [
                        'default' => [
                            'textColor' => '#1066bb',
                            'bgColor' => '#bcedfc',
                        ],
                    ],
                ],
            ],
        ],
    ],
];
```

Глобальные настройки применяются к типу объекта во всех диалогах. Локальные настройки из `entities` при создании `Dialog` уточняют сценарий конкретной формы.

### Связь JavaScript с PHP

| JavaScript-настройка | PHP API | Что происходит |
| --- | --- | --- |
| `entities[].dynamicLoad` | `BaseProvider::fillDialog(Dialog $dialog)` | Провайдер заполняет диалог элементами и вкладками |
| `entities[].dynamicSearch` | `BaseProvider::doSearch(SearchQuery $searchQuery, Dialog $dialog)` | Провайдер добавляет найденные элементы |
| `preselectedItems` | `BaseProvider::getPreselectedItems(array $ids)` | Провайдер возвращает заранее выбранные элементы |
| Динамические дочерние элементы | `BaseProvider::getChildren(Item $parentItem, Dialog $dialog)` | Провайдер добавляет дочерние элементы узла |
| Недавние элементы и `context` | `Dialog::getRecentItems()`, `Dialog::getGlobalRecentItems()` | Провайдер получает историю выбора |

## Антипаттерны

### ❌ Несовпадение `entityId` в PHP и `entities[].id` в JS
```php
// ПЛОХО: в JavaScript указан id project, а здесь projects
'entityId' => 'projects',
```
**Почему плохо:** сервер ищет провайдер строго по идентификатору типа объекта. При несовпадении диалог не загрузит элементы и не выполнит поиск.
**Как надо:** использовать одно и то же значение в настройках модуля, в `entities[].id` и в `entityId` элементов.

### ❌ Параметры типа объекта вне `options`
```php
// ПЛОХО: dynamicLoad лежит рядом с options
[
    'id' => 'project',
    'dynamicLoad' => true,
    'options' => [],
]
```
**Почему плохо:** JavaScript-часть расширения читает только `id` и `options` элемента массива, остальные соседние ключи она игнорирует. Загрузка и поиск останутся выключенными.
**Как надо:** передавать `dynamicLoad`, `dynamicSearch`, `searchFields` и `itemOptions` внутри `options`.

## Чек-лист

- [ ] `entityId` в настройках модуля совпадает с `entities[].id` в JavaScript?
- [ ] `provider.moduleId` и `provider.className` указывают на существующий класс?
- [ ] `dynamicLoad`, `dynamicSearch` и `searchFields` лежат внутри `options`, а не рядом?
- [ ] Расширение с `settings.entities` подключено в `extensions`?
- [ ] Ключ `ui.entity-selector` защищен `readonly => true`?

## Связанные разделы

- @docs/ui/entity-selector/data-providers-provider.md — создание провайдера.
- @docs/ui/entity-selector/data-providers-filters.md — фильтры типа объекта.
- @docs/ui/entity-selector/data-providers-php-dialog.md — серверный `Dialog`.
