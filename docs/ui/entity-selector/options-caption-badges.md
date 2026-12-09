---
title: "Параметры подписи и бейджей"
description: "CaptionOptions, BadgesOptions и ItemBadgeOptions: fitContent, maxWidth, justifyContent и оформление одного бейджа элемента."
ai_summary: "CaptionOptions задает отображение подписи: fitContent, maxWidth и justifyContent. BadgesOptions управляет группой бейджей теми же полями. ItemBadgeOptions описывает один бейдж: title, textColor, bgColor и border. Параметры передают в ItemOptions.captionOptions, badgesOptions и badges."
tags: [bitrix, ui, entity-selector, options, caption, badges, javascript]
---

# Параметры подписи и бейджей

## Описание

`CaptionOptions` задает отображение подписи элемента или DOM-узла элемента. `BadgesOptions` задает отображение группы бейджей. `ItemBadgeOptions` описывает один бейдж.

Параметры подписи можно передать в `ItemOptions.captionOptions` или в параметры DOM-узла элемента. Параметры группы бейджей передавайте в `ItemOptions.badgesOptions`, если нужно настроить расположение всех бейджей элемента.

## Границы

- Покрывает: `CaptionOptions`, `BadgesOptions`, `ItemBadgeOptions` — `fitContent`, `maxWidth`, `justifyContent`, `title`, цвета и `border`.
- Не покрывает: классы `ItemBadge` и `TextNode`, общие `AvatarOptions` и поля элемента.
- Смежное — `@docs/ui/entity-selector/options.md`: `TextNodeOptions` и `AvatarOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-item-options.md`: `captionOptions` и `badges`.

## Как выбрать

- Если стиль нужен одному элементу — задавайте его в `ItemOptions`.
- Если стиль нужен всем элементам типа — задавайте общие `badgeOptions` на уровне типа объекта.

## Параметры

**CaptionOptions**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `fitContent` | `boolean` | Запрещает подписи растягиваться на свободную ширину |
| `maxWidth` | `number` или `string` | Максимальная ширина подписи |
| `justifyContent` | `'left'`, `'right'` или `'center'` | Выравнивание подписи |

**BadgesOptions**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `fitContent` | `boolean` | Запрещает группе бейджей растягиваться на свободную ширину |
| `maxWidth` | `number` или `string` | Максимальная ширина группы бейджей |
| `justifyContent` | `'left'`, `'right'` или `'center'` | Выравнивание группы бейджей |

**ItemBadgeOptions**

| Параметр | Тип | Описание |
| --- | --- | --- |
| `title` | `string` или `TextNodeOptions` | Текст бейджа |
| `textColor` | `string` | Цвет текста бейджа |
| `bgColor` | `string` | Цвет фона бейджа |
| `border` | `string` | CSS-значение рамки бейджа |

Бейджи передаются в `ItemOptions.badges`. Для текста бейджа используйте строку или `TextNodeOptions`; HTML-содержимое передавайте только для доверенной разметки.

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    items: [
        {
            id: 1,
            entityId: 'project',
            title: 'Проект внедрения',
            caption: 'до 30 июня',
            captionOptions: {
                fitContent: true,
                justifyContent: 'right',
            },
            badges: [
                {
                    title: 'Новый',
                    bgColor: '#e7f5ff',
                    textColor: '#1d6fd6',
                },
            ],
            badgesOptions: {
                maxWidth: 160,
            },
        },
    ],
});
```

## Антипаттерны

### ❌ Бейджи для передачи важного состояния
```js
// ПЛОХО: единственный признак ошибки — цветной бейдж
badges: [{ title: '!', bgColor: '#ff0000' }]
```
**Почему плохо:** цвет и символ не объясняют состояние, а скринридер прочитает только текст бейджа. Смысл теряется.
**Как надо:** давать бейджу понятный текст и дублировать состояние в доступном описании элемента.

### ❌ `maxWidth` больше доступной ширины

```js
badgesOptions: { maxWidth: 900 }
```
**Почему плохо:** группа бейджей или подпись выходит за контейнер и перекрывает соседние элементы.
**Как надо:** задавать `maxWidth` с учетом компактного режима и мобильной ширины.

### ❌ Разные стили бейджей в одном списке

```js
badges: [
    { title: 'Новый', bgColor: '#e7f5ff' },
    { title: 'Важно', bgColor: '#ff0000' },
]
```
**Почему плохо:** случайные цвета делают список визуально шумным и мешают выделить действительно важное.
**Как надо:** задавать общие `badgeOptions` на уровне типа объекта.

## Чек-лист

- [ ] Бейдж несет понятный текст, а не только цвет или символ?
- [ ] `maxWidth` подписи и бейджей учитывает компактный и мобильный режим?
- [ ] Стили бейджей заданы единообразно, а не случайными цветами?
- [ ] HTML в `title` бейджа используется только для доверенной разметки?

## Связанные разделы

- @docs/ui/entity-selector/options.md — `TextNodeOptions` и `AvatarOptions`.
- @docs/ui/entity-selector/dialog-item-options.md — `captionOptions` и `badges`.
- @docs/ui/entity-selector/dialog-badge-textnode.md — классы `ItemBadge` и `TextNode`.
