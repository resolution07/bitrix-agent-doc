---
title: "TagSelector: поле с тегами"
description: "TagSelector в ui.entity-selector: создание поля, renderTo, связь с Dialog, локальные items, preselectedItems и ограничения readonly и locked."
ai_summary: "TagSelector показывает выбранные элементы тегами и может быть связан с Dialog через dialogOptions. Начальные теги задают в items, серверные выбранные элементы — в preselectedItems парами entityId и id. renderTo() отрисовывает селектор в контейнер, targetNode диалога должен быть реальным DOM-элементом. readonly запрещает менять теги, locked блокирует интерактивность."
tags: [bitrix, ui, entity-selector, tag-selector, dialog, javascript]
---

# TagSelector: поле с тегами

## Описание

`TagSelector` показывает выбранные элементы в виде тегов. Виджет можно использовать отдельно или связать с `Dialog`, чтобы пользователь выбирал элементы из диалога.

TagSelector подходит для множественного выбора участников, наблюдателей и связанных объектов, где выбранные значения должны оставаться видимыми в форме.

Если передать `dialogOptions`, `TagSelector` создаст связанный `Dialog`. При выборе элемента в диалоге тег добавится в поле, а при удалении тега выбор снимется в диалоге.

## Границы

- Покрывает: `TagSelector` — создание, `renderTo()`, связь с `Dialog` через `dialogOptions`, локальные `items`, `preselectedItems`, `readonly`, `locked`, `deselectable`.
- Не покрывает: полный список параметров, методы `TagSelector`, класс `TagItem` и события.
- Смежное — `@docs/ui/entity-selector/tag-selector-options.md`: все параметры селектора и тега.
- Смежное — `@docs/ui/entity-selector/tag-selector-methods.md`: методы `TagSelector`.

## Как выбрать

- Если теги выбираются из диалога — передавайте `dialogOptions`.
- Если теги уже известны локально — передавайте `items`.
- Если нужно показать форму без редактирования — `readonly`.
- Если нужно временно заблокировать поле — `locked`.
- Если часть тегов нельзя удалять — `deselectable: false`.

## Параметры

- `items` — локальные начальные теги `TagItemOptions`.
- `dialogOptions` — параметры связанного `Dialog`.
- `multiple` — разрешает несколько тегов, по умолчанию `true`.
- `addButtonCaption` — текст кнопки добавления.
- `showTextBox` — показывает текстовое поле.
- `readonly` — запрещает изменение выбранных тегов.
- `locked` — блокирует интерактивность селектора.
- `deselectable` — разрешает удалять теги, по умолчанию `true`.

| Параметр | Что блокирует | Когда использовать |
| --- | --- | --- |
| `readonly` | Изменение выбранных тегов | Когда форму нужно показать без редактирования выбора |
| `locked` | Интерактивность селектора | Когда нужно временно заблокировать поле на время внешнего действия |
| `deselectable` | Удаление конкретного тега или всех тегов по умолчанию | Когда часть выбранных значений должна остаться в форме |

## Пример

```js
import { TagSelector } from 'ui.entity-selector';

const container = document.getElementById('observers-selector');

if (container)
{
    const selector = new TagSelector({
        multiple: true,
        addButtonCaption: 'Выбрать',
        dialogOptions: {
            targetNode: container,
            context: 'MY_MODULE_OBSERVERS',
            enableSearch: true,
            entities: [
                {
                    id: 'user',
                    dynamicLoad: true,
                    dynamicSearch: true,
                },
            ],
            preselectedItems: [
                ['user', 1],
            ],
            events: {
                'Item:onDeselect': (event) => {
                    const { item } = event.getData();

                    console.log(item.getEntityId(), item.getId());
                },
            },
        },
    });

    selector.renderTo(container);
}
```

`TagSelector` отрисовывается в контейнер, а диалог использует тот же элемент как точку привязки.

Передача выбранных элементов:

| Что нужно сделать | Где передать | Что передавать |
| --- | --- | --- |
| Показать готовые локальные теги | `TagSelector.items` | Объекты с `id`, `entityId`, `title` и параметрами тега |
| Открыть диалог с локально выбранными элементами | `Dialog.selectedItems` внутри `dialogOptions` | Полные локальные элементы `ItemOptions` |
| Загрузить выбранные элементы с сервера | `dialogOptions.preselectedItems` | Пары `[entityId, id]`, которые обработает провайдер |

## Антипаттерны

### ❌ `targetNode`, которого нет в DOM
```js
// ПЛОХО: элемента с таким id нет
dialogOptions: { targetNode: document.getElementById('missing') }
```
**Почему плохо:** диалог не сможет позиционироваться относительно точки привязки и не откроется корректно.
**Как надо:** проверять результат `getElementById()` перед созданием селектора.

### ❌ `preselectedItems` для локальных данных
```js
// ПЛОХО: пары идентификаторов обрабатывает только провайдер
preselectedItems: [['user', 1]]
```
**Почему плохо:** без провайдера пары не превратятся в элементы, и теги не появятся.
**Как надо:** для локальных данных передавать полные объекты в `items` или `selectedItems`.

## Чек-лист

- [ ] `targetNode` диалога существует в DOM на момент создания?
- [ ] Локальные теги переданы в `items`, а не в `preselectedItems`?
- [ ] Серверные выбранные элементы переданы парами `[entityId, id]`?
- [ ] `readonly`, `locked` или `deselectable` выбраны по смыслу сценария?

## Связанные разделы

- @docs/ui/entity-selector/tag-selector-options.md — все параметры селектора и тега.
- @docs/ui/entity-selector/tag-selector-methods.md — методы `TagSelector`.
- @docs/ui/entity-selector/tag-selector-events.md — события поля с тегами.
- @docs/ui/entity-selector/dialog.md — окно выбора.
