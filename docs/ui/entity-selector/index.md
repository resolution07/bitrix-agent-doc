---
title: "Обзор ui.entity-selector"
description: "Расширение ui.entity-selector: виджеты Dialog и TagSelector, PHP-провайдеры, подключение через Extension::load и минимальный локальный элемент."
ai_summary: "ui.entity-selector — JavaScript-расширение для выбора пользователей, подразделений и объектов модуля. Оно экспортирует Dialog и TagSelector, а PHP-классы Bitrix\\UI\\EntitySelector загружают элементы, выполняют серверный поиск и работают с недавними. Из PHP расширение подключают через Extension::load('ui.entity-selector'), в модульном JavaScript классы импортируют из ui.entity-selector. Локальный элемент содержит id, entityId и title."
tags: [bitrix, ui, entity-selector, dialog, tag-selector, javascript]
---

# Обзор ui.entity-selector

## Описание

`ui.entity-selector` — JavaScript-расширение Bitrix Framework для интерфейсов выбора пользователей, подразделений и объектов модуля. Элементы CRM, объекты каталога и другие типы подключаются через провайдеры соответствующих модулей или через собственный провайдер данных.

Расширение экспортирует два основных виджета:

- `Dialog` — всплывающее окно выбора объектов;
- `TagSelector` — поле, которое показывает выбранные объекты тегами.

JavaScript-классы создают интерфейс в браузере и обрабатывают выбор пользователя. PHP-классы `Bitrix\UI\EntitySelector` загружают элементы, выполняют серверный поиск, возвращают заранее выбранные элементы и работают с недавними элементами.

## Границы

- Покрывает: расширение `ui.entity-selector` — виджеты `Dialog` и `TagSelector`, PHP-классы `Bitrix\UI\EntitySelector`, подключение через `Extension::load()`.
- Не покрывает: конкретные параметры диалога и работу провайдеров.
- Смежное — `@docs/ui/entity-selector/dialog.md`: окно выбора `Dialog`.
- Смежное — `@docs/ui/entity-selector/tag-selector.md`: поле с тегами `TagSelector`.

## Как выбрать

- Если нужно всплывающее окно выбора — используйте `Dialog`.
- Если нужно поле с выбранными значениями в форме — используйте `TagSelector`.
- Если элементы известны на странице — `items`; если нужен сервер — провайдер.

## Параметры

| Задача | Статья |
| --- | --- |
| Открыть список рядом с кнопкой или полем, настроить параметры, методы и события | @docs/ui/entity-selector/dialog.md |
| Показать выбранные элементы тегами | @docs/ui/entity-selector/tag-selector.md |
| Загрузить элементы с сервера или зарегистрировать свой тип объекта | @docs/ui/entity-selector/data-providers.md |
| Выбрать пользователей, отделы, проекты, чаты или чат-ботов | @docs/ui/entity-selector/standard-providers.md |
| Настроить общие структуры отображения | @docs/ui/entity-selector/options.md |

Минимальный локальный элемент содержит три поля:

| Поле | Тип | Назначение |
| --- | --- | --- |
| `id` | `number` или `string` | Идентификатор элемента внутри типа объекта |
| `entityId` | `string` | Идентификатор типа объекта, например `user` |
| `title` | `string` | Текст элемента в диалоге или теге |

## Пример

```php
\Bitrix\Main\UI\Extension::load('ui.entity-selector');
```

```js
import { Dialog, TagSelector } from 'ui.entity-selector';
```

Если расширение нужно подключить перед созданием диалога, используйте `Runtime.loadExtension`. Метод загружает расширение в браузере и возвращает экспорты после загрузки.

```js
import { Runtime } from 'main.core';

Runtime.loadExtension('ui.entity-selector').then((exports) => {
    const { Dialog } = exports;
    const button = document.getElementById('responsible-button');

    if (!button)
    {
        return;
    }

    const dialog = new Dialog({
        targetNode: button,
        items: [
            {
                id: 1,
                entityId: 'user',
                title: 'Иван Петров',
            },
        ],
    });

    button.addEventListener('click', () => {
        dialog.show();
    });
});
```

### Основные правила

- `targetNode` должен быть существующим DOM-элементом. Проверяйте результат `document.getElementById()` перед созданием `Dialog` или `TagSelector`.
- `entities[].id` задает тип объекта для серверной загрузки и поиска и должен совпадать с `entityId` PHP-провайдера.
- `items[].entityId` локального элемента должен совпадать с `entities[].id`, если элементы относятся к одному типу.
- `dynamicLoad` и `dynamicSearch` работают только для типа объекта с зарегистрированным доступным PHP-провайдером.
- `context` задавайте отдельно для разных форм, чтобы недавние элементы не смешивались.

## Антипаттерны

### ❌ Создание `Dialog` без существующего `targetNode`
```js
// ПЛОХО: элемента может не быть на странице
const dialog = new Dialog({
    targetNode: document.getElementById('responsible-button'),
});
```
**Почему плохо:** `getElementById()` возвращает `null`, если узла нет или он еще не отрисован. Диалог не сможет позиционироваться относительно точки привязки.
**Как надо:** проверять результат поиска и создавать виджет только при существующем элементе.

### ❌ `dynamicLoad` для типа без провайдера
```js
// ПЛОХО: тип project не зарегистрирован в настройках модуля
entities: [{ id: 'project', dynamicLoad: true }]
```
**Почему плохо:** серверная часть ищет PHP-провайдер по `entityId`. Без провайдера диалог останется без элементов, а поиск не вернет результатов.
**Как надо:** регистрировать провайдер или использовать стандартный тип объекта.

## Чек-лист

- [ ] Расширение подключено через `Extension::load('ui.entity-selector')` или импорт?
- [ ] `targetNode` проверен перед созданием виджета?
- [ ] `entities[].id` совпадает с `entityId` провайдера?
- [ ] `dynamicLoad` не включен для типа без провайдера?
- [ ] `context` задан отдельно для каждой формы?

## Связанные разделы

- @docs/ui/entity-selector/dialog.md — окно выбора `Dialog`.
- @docs/ui/entity-selector/tag-selector.md — поле с тегами `TagSelector`.
- @docs/ui/entity-selector/data-providers.md — провайдеры данных.
- @docs/framework/extensions/extension-usage.md — подключение расширений.
