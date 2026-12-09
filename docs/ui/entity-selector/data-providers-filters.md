---
title: "Фильтры типа объекта"
description: "BaseFilter в ui.entity-selector: регистрация фильтра, id в entities[].filters, методы isAvailable и apply, скрытие элементов через setHidden."
ai_summary: "Фильтр — PHP-класс, наследующий Bitrix\\UI\\EntitySelector\\BaseFilter, который меняет набор элементов после загрузки провайдером. Фильтр регистрируют в настройках модуля с entityId, id и className. В JavaScript идентификатор передают в entities[].filters вместе с options. Класс реализует isAvailable() и apply(array $items, Dialog $dialog)."
tags: [bitrix, ui, entity-selector, providers, filters, php]
---

# Фильтры типа объекта

## Описание

Фильтр — PHP-класс, который наследует `Bitrix\UI\EntitySelector\BaseFilter` и изменяет набор элементов после загрузки провайдером. Используйте фильтр, когда один и тот же тип объекта нужно ограничивать по дополнительным правилам конкретного сценария.

Фильтр применяется к элементам, которые уже добавлены в диалог. Он не заменяет отбор на уровне запроса провайдера, а корректирует готовый набор.

## Границы

- Покрывает: `Bitrix\UI\EntitySelector\BaseFilter`, регистрацию фильтра в `ui.entity-selector`, `isAvailable()`, `apply(array $items, Dialog $dialog)`, `entities[].filters` и `setHidden()`.
- Не покрывает: регистрацию типа объекта, создание провайдера и клиентские параметры `EntityOptions.filters`.
- Смежное — `@docs/ui/entity-selector/data-providers.md`: регистрация типов объектов.
- Смежное — `@docs/ui/entity-selector/data-providers-provider.md`: создание провайдера.

## Как выбрать

- Если нужно ограничить уже загруженный набор по правилам сценария — используйте фильтр `BaseFilter`.
- Если элемент нельзя показывать пользователю вовсе — ограничивайте выборку в провайдере, а не фильтром.
- Если отбор зависит от параметров формы — передавайте их в `options` фильтра.

## Параметры

- `entityId` — тип объекта, к которому применяется фильтр.
- `id` — идентификатор фильтра; передается в `entities[].filters`.
- `className` — полное имя PHP-класса фильтра.
- `options` — параметры, которые получит класс фильтра из JavaScript.
- `isAvailable()` — возвращает `true`, если фильтр доступен текущему пользователю и сценарию.
- `apply(array $items, Dialog $dialog)` — изменяет массив элементов текущего типа.

## Пример

Регистрация фильтра:

```php
<?php

return [
    'ui.entity-selector' => [
        'value' => [
            'filters' => [
                [
                    'entityId' => 'user',
                    'id' => 'my.module.activeUsers',
                    'className' => \My\Module\Integration\UI\EntitySelector\ActiveUsersFilter::class,
                ],
            ],
        ],
        'readonly' => true,
    ],
];
```

```js
const dialog = new Dialog({
    targetNode: button,
    entities: [
        {
            id: 'user',
            filters: [
                {
                    id: 'my.module.activeUsers',
                    options: {
                        departmentId: 15,
                    },
                },
            ],
        },
    ],
});
```

Класс фильтра:

```php
<?php

namespace My\Module\Integration\UI\EntitySelector;

use Bitrix\UI\EntitySelector\BaseFilter;
use Bitrix\UI\EntitySelector\Dialog;

final class ActiveUsersFilter extends BaseFilter
{
    public function isAvailable(): bool
    {
        return true;
    }

    public function apply(array $items, Dialog $dialog): void
    {
        foreach ($items as $item)
        {
            if ($item->getCustomData()->get('active') !== true)
            {
                $item->setHidden();
            }
        }
    }
}
```

## Антипаттерны

### ❌ Фильтр без `isAvailable()`
```php
// ПЛОХО: базовый контракт не выполнен
final class ActiveUsersFilter extends BaseFilter
{
}
```
**Почему плохо:** сервер не сможет определить доступность фильтра для пользователя, и сценарий ограничения станет непредсказуемым.
**Как надо:** реализовать `isAvailable()` с проверкой прав и `apply()` с изменением набора.

### ❌ Фильтрация через скрытие вместо отбора
```php
// ПЛОХО: элемент остается в диалоге и может участвовать в поиске
$item->setHidden();
```
**Почему плохо:** скрытый элемент все равно передан на клиент и может попасть в выдачу поиска или историю.
**Как надо:** не добавлять элемент в диалог или исключать его на уровне провайдера, если он недоступен сценарию.

### ❌ `id` фильтра без пространства имен модуля

```php
'id' => 'activeUsers',
```
**Почему плохо:** короткие идентификаторы пересекаются между модулями, и в `entities[].filters` подключается чужой фильтр.
**Как надо:** использовать префикс модуля, например `my.module.activeUsers`.

## Чек-лист

- [ ] Класс фильтра наследует `BaseFilter` и реализует `isAvailable()` с проверкой прав?
- [ ] `id` фильтра содержит префикс модуля и совпадает с `entities[].filters[].id`?
- [ ] `apply()` не скрывает недоступные элементы через `setHidden()` вместо исключения из выдачи?
- [ ] `options` фильтра читаются из `entities[].filters` и доходят до класса?
- [ ] Скрытые фильтром элементы не остаются доступными в поиске и истории?

## Связанные разделы

- @docs/ui/entity-selector/data-providers.md — регистрация типов объектов.
- @docs/ui/entity-selector/data-providers-provider.md — создание провайдера.
- @docs/ui/entity-selector/dialog-entity-options.md — `entities[].filters`.
