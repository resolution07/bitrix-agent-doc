---
title: "Класс TagItem"
description: "TagItem: один тег в TagSelector, методы getId, getEntityId, getTitle, setTitle, setDeselectable, render, remove и getContainer."
ai_summary: "new TagItem(itemOptions) создает тег, но обычно теги создает TagSelector.addTag(). Методы getId и getEntityId возвращают идентификацию, getTitle и setTitle — текст, setDeselectable управляет удалением, setClickable — кликабельностью. render перерисовывает тег, remove удаляет его с анимацией и возвращает Promise."
tags: [bitrix, ui, entity-selector, tag-selector, tagitem, javascript]
---

# Класс TagItem

## Описание

`new TagItem(itemOptions)` создает тег. Обычно теги создает `TagSelector.addTag()`.

`TagItem` хранит данные одного тега: идентификацию типа объекта, текст, аватар, цвета и поведение при клике. DOM-элементы тега доступны через методы `getContainer()`, `getContentContainer()`, `getAvatarContainer()`, `getTitleContainer()` и `getRemoveIcon()`.

## Границы

- Покрывает: `TagItem` — `getId()`, `getEntityId()`, `getTitle()`, `setTitle()`, `setDeselectable()`, `setClickable()`, `render()`, `remove()`.
- Не покрывает: `TagSelectorOptions`, `TagItemOptions` и события селектора.
- Смежное — `@docs/ui/entity-selector/tag-selector-methods.md`: методы `TagSelector`.
- Смежное — `@docs/ui/entity-selector/tag-selector-options.md`: `TagItemOptions`.

## Параметры

**Идентификация и текст**

| Метод | Что делает |
| --- | --- |
| `getId()` | Возвращает идентификатор тега |
| `getEntityId()` | Возвращает идентификатор типа объекта |
| `getEntityType()` | Возвращает тип тега внутри объекта |
| `getSelector()` | Возвращает родительский `TagSelector` |
| `getTitle()` / `setTitle(title)` | Текст тега |
| `getLink()` | Ссылка тега |
| `getOnclick()` | Обработчик клика |
| `getCustomData()` | Пользовательские данные тега |

**Вид**

| Метод | Что делает |
| --- | --- |
| `getAvatar()` / `setAvatar(avatar)` | Аватар тега |
| `getAvatarOption(option)` / `setAvatarOption(option, value)` | Параметр аватара |
| `setAvatarOptions(options)` | Параметры аватара |
| `getTextColor()` / `setTextColor(color)` | Цвет текста |
| `getBgColor()` / `setBgColor(color)` | Цвет фона |
| `getFontWeight()` / `setFontWeight(weight)` | Насыщенность шрифта |
| `getMaxWidth()` / `setMaxWidth(width)` | Максимальная ширина |

**Поведение и DOM**

| Метод | Что делает |
| --- | --- |
| `setDeselectable(flag)` / `isDeselectable()` | Возможность удалить тег |
| `setClickable(flag)` / `isClickable()` | Кликабельность тега |
| `render()` | Перерисовывает тег в DOM |
| `remove(animate)` | Удаляет тег. Возвращает `Promise` |
| `show()` | Анимирует появление тега. Возвращает `Promise` |
| `getContainer()` | DOM-элемент тега |
| `getContentContainer()` | DOM-элемент содержимого |
| `getAvatarContainer()` | DOM-элемент аватара |
| `getTitleContainer()` | DOM-элемент текста |
| `getRemoveIcon()` | DOM-элемент иконки удаления |
| `isRendered()` | Возвращает `true`, если тег отрисован |

## Пример

```js
const tag = selector.addTag({
    id: 3,
    entityId: 'user',
    title: 'Петр Сидоров',
    clickable: true,
    onclick: () => openProfile(3),
});

tag.setBgColor('#e7f5ff');
tag.setDeselectable(false);
```

## Антипаттерны

### ❌ Создание `TagItem` напрямую вместо `addTag()`
```js
// ПЛОХО: тег не зарегистрирован в селекторе
const tag = new TagItem({ id: 1, entityId: 'user', title: 'Иван Петров' });
tag.render();
```
**Почему плохо:** `TagSelector` не знает о теге: он не попадет в `getTags()`, не обновит высоту селектора и не свяжется с диалогом.
**Как надо:** добавлять теги через `selector.addTag(tagOptions)`.

### ❌ `remove()` без обработки `Promise`
```js
// ПЛОХО: анимация удаления еще не завершена
tag.remove(true);
console.log(selector.getTags());
```
**Почему плохо:** `remove()` возвращает `Promise`, и список тегов обновится после завершения анимации.
**Как надо:** дождаться `await tag.remove(true)` или вызывать `updateTags()` после завершения.

### ❌ Кликабельный тег без обработчика

```js
selector.addTag({ id: 1, entityId: 'user', title: 'Иван', clickable: true });
```
**Почему плохо:** пользователь видит активный тег, но клик ничего не делает.
**Как надо:** передавать `onclick` вместе с `clickable: true`.

## Чек-лист

- [ ] Тег создается через `selector.addTag()`, а не конструктором напрямую?
- [ ] Результат `remove()` обрабатывается как `Promise`?
- [ ] При `clickable: true` задан `onclick`?
- [ ] Изменение цвета или текста идет через методы `TagItem`, а не через DOM?

## Связанные разделы

- @docs/ui/entity-selector/tag-selector-methods.md — методы `TagSelector`.
- @docs/ui/entity-selector/tag-selector-options.md — `TagItemOptions`.
- @docs/ui/entity-selector/tag-selector-events.md — событие `TagItem:onClick`.
