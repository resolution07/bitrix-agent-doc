---
title: "Методы TagSelector"
description: "Методы TagSelector: renderTo, getTags, addTag, removeTag, setReadonly, lock, работа с текстовым полем, кнопками и оформлением тегов."
ai_summary: "renderTo(node) отрисовывает селектор, getTags и addTag управляют тегами, removeTag удаляет тег, updateTags перерисовывает список. Состояние меняют setReadonly, setLocked и setDeselectable. Текстовое поле обслуживают getTextBoxValue, clearTextBox и focusTextBox, кнопки — showAddButton и setAddButtonCaption, оформление — setTagTextColor и setTagBgColor."
tags: [bitrix, ui, entity-selector, tag-selector, methods, javascript]
---

# Методы TagSelector

## Описание

Методы `TagSelector` управляют отрисовкой, тегами, состоянием селектора, текстовым полем, кнопками и оформлением тегов по умолчанию. В аргументах `node` — DOM-элемент для отрисовки, `tagOptions` — объект `TagItemOptions`, `item` — экземпляр `TagItem` или объект `{ id, entityId }`, `animate` — флаг анимации удаления.

## Границы

- Покрывает: методы `TagSelector` — `renderTo()`, `getTags()`, `addTag()`, `removeTag()`, `updateTags()`, `setReadonly()`, `setLocked()`, работу с полем и кнопками.
- Не покрывает: параметры селектора, класс `TagItem` и события.
- Смежное — `@docs/ui/entity-selector/tag-selector.md`: создание и связь с диалогом.
- Смежное — `@docs/ui/entity-selector/tag-selector-tagitem.md`: методы `TagItem`.

## Как выбрать

- Если теги известны при создании — передавайте их в `TagSelectorOptions.items`.
- Если тег добавляется позже — вызывайте `addTag()` после `renderTo()`.

## Параметры

**Отображение и связь с Dialog**

| Метод | Что делает |
| --- | --- |
| `renderTo(node)` | Отрисовывает селектор внутри DOM-элемента |
| `isRendered()` | Возвращает `true`, если селектор отрисован |
| `getDialog()` | Возвращает связанный диалог |
| `setDialog(dialog)` | Задает связанный диалог |

**Теги**

| Метод | Что делает |
| --- | --- |
| `getTags()` | Возвращает все теги |
| `getTag(tagItem)` | Возвращает тег по `TagItem` или `{ id, entityId }` |
| `addTag(tagOptions)` | Добавляет тег |
| `removeTag(item, animate)` | Удаляет тег |
| `removeTags()` | Удаляет все теги |
| `updateTags()` | Перерисовывает теги и пересчитывает высоту |

**Состояние**

| Метод | Что делает |
| --- | --- |
| `isMultiple()` | Проверяет множественный выбор |
| `setReadonly(flag)` / `isReadonly()` | Режим только для чтения |
| `setLocked(flag)` / `lock()` / `unlock()` / `isLocked()` | Блокировка ввода |
| `setDeselectable(flag)` / `isDeselectable()` | Возможность удалять теги по умолчанию |

**Текстовое поле**

| Метод | Что делает |
| --- | --- |
| `getTextBox()` / `getTextBoxValue()` | DOM-элемент и текущее значение |
| `clearTextBox()` | Очищает поле |
| `showTextBox()` / `hideTextBox()` | Показывает и скрывает поле |
| `focusTextBox()` | Переводит фокус в поле |
| `setTextBoxAutoHide(autoHide)` | Управляет автоскрытием |
| `getTextBoxWidth()` / `setTextBoxWidth(width)` | Ширина поля |
| `getPlaceholder()` / `setPlaceholder(text)` | Текст пустого поля |

**Кнопки и оформление**

| Метод | Что делает |
| --- | --- |
| `getAddButton()` / `getAddButtonLink()` | DOM-элементы кнопки добавления |
| `getAddButtonCaption()` / `setAddButtonCaption(caption)` | Текст кнопки |
| `getAddButtonCaptionMore()` / `setAddButtonCaptionMore(caption)` | Текст кнопки при наличии тегов |
| `showAddButton()` / `hideAddButton()` | Видимость кнопки добавления |
| `getCreateButton()` / `showCreateButton()` / `hideCreateButton()` | Кнопка создания |
| `getTagAvatar()` / `setTagAvatar(avatar)` | Аватар тега по умолчанию |
| `getTagTextColor()` / `setTagTextColor(color)` | Цвет текста тега |
| `getTagBgColor()` / `setTagBgColor(color)` | Цвет фона тега |
| `getTagMaxWidth()` / `setTagMaxWidth(width)` | Максимальная ширина тега |
| `getMaxHeight()` / `setMaxHeight(height)` | Высота селектора |

## Пример

```js
selector.addTag({
    id: 2,
    entityId: 'user',
    title: 'Мария Иванова',
});

selector.removeTag({
    id: 1,
    entityId: 'user',
});
```

Добавление введенного текста как тега:

```js
const selector = new TagSelector({
    showTextBox: true,
    events: {
        onEnter: (event) => {
            const selector = event.getTarget();
            const title = selector.getTextBoxValue().trim();

            if (title !== '')
            {
                selector.addTag({
                    id: Date.now(),
                    entityId: 'manual',
                    title,
                });

                selector.clearTextBox();
            }
        },
    },
});
```

## Антипаттерны

### ❌ `addTag()` до `renderTo()`
```js
// ПЛОХО: селектор еще не отрисован
selector.addTag({ id: 1, entityId: 'user', title: 'Иван Петров' });
selector.renderTo(container);
```
**Почему плохо:** до отрисовки у селектора нет DOM-контейнера, и тег некуда вставить. `updateTags()` не восстановит пропущенный тег.
**Как надо:** передавать начальные теги в `items` или вызывать `addTag()` после `renderTo()`.

### ❌ `Date.now()` как идентификатор серверного тега

```js
selector.addTag({ id: Date.now(), entityId: 'user', title: 'Иван' });
```
**Почему плохо:** временный `id` не связан с записью, и тег нельзя восстановить при следующей загрузке.
**Как надо:** использовать постоянный идентификатор объекта.

## Чек-лист

- [ ] `addTag()` вызывается после `renderTo()` или начальные теги переданы в `items`?
- [ ] Для тегов используется постоянный `id`, а не `Date.now()`?
- [ ] `updateTags()` вызывается после массового изменения тегов?
- [ ] Состояние меняется через `setReadonly()` или `setLocked()` по смыслу задачи?

## Связанные разделы

- @docs/ui/entity-selector/tag-selector.md — создание и связь с диалогом.
- @docs/ui/entity-selector/tag-selector-tagitem.md — методы `TagItem`.
- @docs/ui/entity-selector/tag-selector-events.md — события селектора.
