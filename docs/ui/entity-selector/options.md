---
title: "Общие параметры: TextNodeOptions и AvatarOptions"
description: "TextNodeOptions и AvatarOptions в ui.entity-selector: text и type TEXT или HTML, bgSize, bgColor, bgImage, border, borderRadius и icon."
ai_summary: "TextNodeOptions задает текстовое или HTML-содержимое для заголовков, подзаголовков, подписей и бейджей через поля text и type. type принимает TEXT или HTML; HTML допустим только для доверенной строки. AvatarOptions задает CSS-значения фона, рамки, скругления и иконку аватара."
tags: [bitrix, ui, entity-selector, options, textnode, avatar, javascript]
---

# Общие параметры: TextNodeOptions и AvatarOptions

## Описание

Общие структуры параметров используют несколько классов `ui.entity-selector`: диалог, элементы, вкладки и теги. В этой статье описаны `TextNodeOptions` и `AvatarOptions`.

Выбирайте уровень настройки по сценарию. Для одного элемента задавайте параметр в самом элементе. Для всех элементов типа объекта используйте `EntityOptions.itemOptions` или `EntityOptions.tagOptions`.

## Границы

- Покрывает: `TextNodeOptions` (`text`, `type` `TEXT` или `HTML`) и `AvatarOptions` (`bgSize`, `bgColor`, `bgImage`, `border`, `borderRadius`, `icon`).
- Не покрывает: `CaptionOptions`, `BadgesOptions`, `HeaderOptions` и поля `ItemOptions`.
- Смежное — `@docs/ui/entity-selector/options-caption-badges.md`: подписи и бейджи.
- Смежное — `@docs/ui/entity-selector/dialog-item-options.md`: поля элемента.

## Как выбрать

- Если нужен текст без разметки — передавайте строку или `type: 'TEXT'`.
- Если нужна доверенная разметка — передавайте `type: 'HTML'`.

## Параметры

**TextNodeOptions**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `text` | `string` | Текст или HTML-строка |
| `type` | `TextNodeType` | Тип содержимого: `TEXT` или `HTML` |

Передавайте `type: 'HTML'` только для доверенной HTML-строки. Для пользовательского ввода используйте `type: 'TEXT'` или строку.

**AvatarOptions**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `bgSize` | `string` | CSS-значение размера фонового изображения |
| `bgColor` | `string` | Цвет фона |
| `bgImage` | `string` | CSS-значение фонового изображения |
| `border` | `string` | CSS-значение рамки |
| `borderRadius` | `string` | CSS-значение скругления |
| `outline` | `string` | CSS-значение внешней рамки |
| `outlineOffset` | `string` | CSS-смещение внешней рамки |
| `icon` | `string` | Иконка аватара |
| `iconColor` | `string` | Цвет иконки |

В поля с CSS-значениями передавайте только значения, которые ожидает соответствующее CSS-свойство. Для изображений используйте заранее подготовленные пути или доверенные URL.

## Пример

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

```js
const selector = new TagSelector({
    tagAvatarOptions: {
        bgColor: '#e7f5ff',
        iconColor: '#1d6fd6',
    },
});
```

## Антипаттерны

### ❌ `type: 'HTML'` для пользовательского ввода
```js
// ПЛОХО: значение пришло из формы и вставляется как разметка
title: { text: requestTitle, type: 'HTML' }
```
**Почему плохо:** HTML-содержимое вставляется в DOM как разметка. Пользовательское значение может содержать теги и обработчики, что приводит к XSS.
**Как надо:** использовать строку или `type: 'TEXT'`, а HTML передавать только из доверенного шаблона.

### ❌ CSS-значение без единиц измерения
```js
// ПЛОХО: borderRadius ожидает CSS-значение
avatarOptions: { borderRadius: 8 }
```
**Почему плохо:** числовое значение без единиц может быть проигнорировано браузером.
**Как надо:** передавать строку, например `'8px'` или `'50%'`.

## Чек-лист

- [ ] Для пользовательского ввода используется `type: 'TEXT'` или строка?
- [ ] `type: 'HTML'` применяется только к доверенной разметке?
- [ ] CSS-значения передаются строками с единицами измерения?
- [ ] Общие параметры заданы на уровне `EntityOptions`, а не в каждом элементе?

## Связанные разделы

- @docs/ui/entity-selector/options-caption-badges.md — подписи и бейджи.
- @docs/ui/entity-selector/options-header-footer.md — заголовок и футер.
- @docs/ui/entity-selector/dialog-item-options.md — поля элемента.
