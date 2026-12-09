---
title: "Классы ItemBadge и TextNode"
description: "ItemBadge и TextNode в ui.entity-selector: текст и цвета бейджа, renderTo, текст или HTML в TextNode, типы TEXT и HTML, безопасный вывод."
ai_summary: "ItemBadge задает бейдж элемента: title, textColor, bgColor, border и renderTo. TextNode хранит текст или HTML для title, subtitle, caption и похожих полей; getText возвращает текст, getType — TEXT, HTML или null, renderTo вставляет содержимое в DOM. HTML допустим только для доверенной разметки."
tags: [bitrix, ui, entity-selector, dialog, badge, textnode, javascript]
---

# Классы ItemBadge и TextNode

## Описание

`ItemBadge` представляет бейдж элемента, а `TextNode` — текстовое или HTML-представление надписей. Класс `TextNode` используют `Item`, `ItemNode` и `ItemBadge` для полей `title`, `subtitle`, `caption` и похожих параметров.

Если поле принимает `string` или `TextNodeOptions`, строку можно передавать напрямую. Объект нужен, когда содержимое должно быть HTML или когда текст задается отдельно от типа.

## Границы

- Покрывает: `ItemBadge` и `TextNode` — `title`, `textColor`, `bgColor`, `border`, `getText()`, `getType()`, `renderTo()`.
- Не покрывает: структуры `ItemBadgeOptions`, `BadgesOptions`, `CaptionOptions` и поля `ItemOptions`.
- Смежное — `@docs/ui/entity-selector/options.md`: `TextNodeOptions`.
- Смежное — `@docs/ui/entity-selector/options-caption-badges.md`: `ItemBadgeOptions` и `BadgesOptions`.

## Как выбрать

- Если нужен обычный текст — передавайте строку или `type: 'TEXT'`.
- Если нужна доверенная статическая разметка — создавайте `TextNode` с `type: 'HTML'`.

## Параметры

**ItemBadge**

| Метод | Что делает |
| --- | --- |
| `getTitle()` / `setTitle(title)` | Текст бейджа |
| `getTextColor()` / `setTextColor(color)` | Цвет текста |
| `getBgColor()` / `setBgColor(color)` | Цвет фона |
| `getBorder()` / `setBorder(border)` | CSS-значение рамки |
| `renderTo(target)` | Отрисовывает бейдж внутри DOM-элемента |

**TextNode**

| Метод | Что делает |
| --- | --- |
| `getText()` | Возвращает текст узла |
| `getType()` | Возвращает тип содержимого: `TEXT`, `HTML` или `null` |
| `isNullable()` | Возвращает `true`, если текст не задан |
| `renderTo(element)` | Вставляет текст в DOM-элемент как текст или HTML |
| `toString()` | Возвращает текст узла или пустую строку |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    items: [
        {
            id: 1,
            entityId: 'project',
            title: 'Проект внедрения',
            badges: [
                {
                    title: 'Новый',
                    bgColor: '#e7f5ff',
                    textColor: '#1d6fd6',
                },
            ],
        },
    ],
});
```

Текст с HTML-разметкой:

```js
const dialog = new Dialog({
    targetNode: button,
    items: [
        {
            id: 1,
            entityId: 'project',
            title: {
                text: '<b>Проект внедрения</b>',
                type: 'HTML',
            },
        },
    ],
});
```

## Антипаттерны

### ❌ `type: 'HTML'` для пользовательского текста
```js
// ПЛОХО: значение пришло от пользователя и вставляется как HTML
title: { text: userName, type: 'HTML' }
```
**Почему плохо:** `renderTo()` вставляет HTML-содержимое как разметку. Пользовательское значение может содержать теги и обработчики, что приводит к XSS.
**Как надо:** передавать строку или `type: 'TEXT'`, а HTML использовать только для доверенной статической разметки.

### ❌ Пустой `title` у бейджа

```js
badges: [{ bgColor: '#e7f5ff' }]
```
**Почему плохо:** бейдж отрисуется без текста и займет место в строке, не неся смысла.
**Как надо:** задавать `title` или не добавлять бейдж.

## Чек-лист

- [ ] HTML-тип не используется для пользовательских строк?
- [ ] У каждого бейджа задан непустой `title`?
- [ ] `TextNode` создается только там, где действительно нужна разметка?
- [ ] Цвета бейджа задаются допустимыми CSS-значениями?

## Связанные разделы

- @docs/ui/entity-selector/options.md — `TextNodeOptions`.
- @docs/ui/entity-selector/options-caption-badges.md — `ItemBadgeOptions` и `BadgesOptions`.
- @docs/ui/entity-selector/dialog-item-options.md — поля элемента.
