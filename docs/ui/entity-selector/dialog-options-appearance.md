---
title: "Параметры DialogOptions: вид и связи"
description: "Параметры Dialog: header, footer, showAvatars, compactView, context, id, tagSelector, customData и ограничения popupOptions."
ai_summary: "Заголовок и футер принимают строку, HTMLElement, массив узлов или функцию, а их параметры передаются в headerOptions и footerOptions. showAvatars и compactView управляют видом, alwaysShowLabels — подписями вкладок. id позволяет получить диалог через Dialog.getById(), tagSelector связывает его с полем тегов. popupOptions принимает только часть параметров main.popup."
tags: [bitrix, ui, entity-selector, dialog, options, popup, javascript]
---

# Параметры DialogOptions: вид и связи

## Описание

Вторая часть `DialogOptions` отвечает за заголовок, футер, внешний вид, историю недавних элементов и связь с `TagSelector`. Эти параметры не влияют на загрузку данных, но определяют, как диалог выглядит и как на него ссылаться из кода.

## Границы

- Покрывает: `DialogOptions` для заголовка, футера, вида и недавних — `header`, `footer`, `showAvatars`, `compactView`, `context`, `id`, `tagSelector`.
- Не покрывает: источники данных, режим выбора, поиск и загрузку.
- Смежное — `@docs/ui/entity-selector/dialog-options.md`: данные, выбор и окно.
- Смежное — `@docs/ui/entity-selector/dialog-footer.md`: варианты футера.

## Как выбрать

- Если заголовок статический — передавайте строку.
- Если заголовок содержит обработчики — передавайте DOM-узел или класс на основе `DefaultHeader`.

## Параметры

**Заголовок, футер и вид**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `header` | `string`, `HTMLElement`, `HTMLElement[]` или `Function` | Содержимое заголовка диалога |
| `headerOptions` | `Object` | Параметры заголовка |
| `footer` | `string`, `HTMLElement`, `HTMLElement[]` или `Function` | Содержимое футера диалога |
| `footerOptions` | `Object` | Параметры футера |
| `showAvatars` | `boolean` | Показывает аватары элементов. По умолчанию `true` |
| `compactView` | `boolean` | Включает компактное отображение. По умолчанию `false` |
| `alwaysShowLabels` | `boolean` | Показывает подписи вкладок постоянно. По умолчанию `false` |

**Недавние элементы**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `context` | `string` | Строковый ключ сценария для истории недавних |
| `recentItemsLimit` | `number` | Количество недавних элементов. На сервере ограничено `50` |
| `clearUnavailableItems` | `boolean` | Очищает недоступные элементы из недавних. По умолчанию `false` |

**Связь с TagSelector и служебные параметры**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `id` | `string` | Идентификатор диалога для `Dialog.getById(id)` |
| `tagSelector` | `TagSelector` | Связанный селектор тегов |
| `tagSelectorOptions` | `TagSelectorOptions` | Параметры селектора, который создается вместе с диалогом |
| `events` | `Object` | Обработчики событий диалога |
| `customData` | `Object` | Дополнительные данные сценария |

## Пример

```js
const dialog = new Dialog({
    id: 'project-dialog',
    targetNode: button,
    header: 'Выберите проект',
    compactView: true,
    showAvatars: false,
    customData: {
        source: 'task-form',
    },
});
```

### Ограничение popupOptions

`popupOptions` принимает только параметры:

- `overlay`;
- `bindOptions`;
- `targetContainer`;
- `zIndexOptions`;
- `events`;
- `animation`;
- `className`;
- `focusTrap`.

Базовое поведение всплывающих окон описано в @docs/ui/main/popup-options.md.

## Антипаттерны

### ❌ Передача произвольных параметров `main.popup` в `popupOptions`
```js
// ПЛОХО: параметр не входит в разрешенный список и игнорируется
const dialog = new Dialog({
    targetNode: button,
    popupOptions: { autoHide: false, lightShadow: true },
});
```
**Почему плохо:** диалог передает в `main.popup` только часть параметров. Остальные не применяются, и настройка молча не работает.
**Как надо:** использовать разрешенные ключи `popupOptions`, а поведение диалога задавать его собственными параметрами.

### ❌ `id`, совпадающий у двух диалогов

```js
new Dialog({ id: 'selector', targetNode: button1 });
new Dialog({ id: 'selector', targetNode: button2 });
```
**Почему плохо:** `Dialog.getById(id)` вернет не тот экземпляр, а реестр диалогов потеряет однозначность.
**Как надо:** задавать уникальный `id` для каждого диалога.

## Чек-лист

- [ ] `id` диалога уникален на странице?
- [ ] `popupOptions` содержит только разрешенные ключи?
- [ ] Пользовательский текст в `header` и `footer` передается DOM-узлом, а не строкой?
- [ ] `recentItemsLimit` учитывает серверное ограничение?

## Связанные разделы

- @docs/ui/entity-selector/dialog-options.md — данные, выбор и окно.
- @docs/ui/entity-selector/dialog-footer.md — варианты футера.
- @docs/ui/entity-selector/tag-selector.md — связь с полем тегов.
- @docs/ui/main/popup-options.md — параметры всплывающих окон.
