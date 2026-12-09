---
title: "Параметры Button"
description: "Параметры конструктора Button из ui.buttons: text, id, onclick, menu, props, dataset, tag, link, size, color, icon, state, counter и wide."
ai_summary: "Конструктор Button принимает объект параметров. Содержимое и поведение задают text, id, context, disabled, onclick, events, menu, props, dataset, className, tag, link, dropdown, wide. Оформление — size, color, icon, collapsedIcon, iconPosition, state, maxWidth, noCaps, round, dependOnTheme. Кнопки INPUT и SUBMIT не поддерживают иконку и счетчик."
tags: [bitrix, ui, buttons, javascript, parameters]
---

# Параметры Button

## Описание

Конструктор `Button` принимает объект параметров. Чтобы создать кнопку с текстом, передайте `text` и обработчик клика. Остальные параметры задают идентификаторы, атрибуты, меню, тег, ссылку и оформление.

## Границы

- Покрывает: параметры конструктора `Button` — `text`, `id`, `onclick`, `events`, `menu`, `props`, `dataset`, `tag`, `link`, `size`, `color`, `icon`, `state`.
- Не покрывает: методы изменения кнопки, стили Air Design, наборы значений `ButtonColor` и `ButtonSize`.
- Смежное — `@docs/ui/controls/buttons-methods.md`, `@docs/ui/controls/buttons-colors.md`.

## Как выбрать

- Нужна кнопка-ссылка — передавайте `link` в конструктор, а не `setLink()` после создания.
- Нужны иконка или счетчик — тег `BUTTON` или `LINK`; `INPUT` и `SUBMIT` их не поддерживают.

## Параметры

Содержимое и поведение:

| Параметр | Тип | Описание |
| --- | --- | --- |
| `text` | `string` | Текст кнопки. Для `input`-кнопок записывается в `value`, для остальных тегов — в текстовый контейнер. По умолчанию пустая строка |
| `id` | `string` | Идентификатор кнопки внутри объекта `Button`. Метод `getId()` возвращает это значение. По умолчанию `null` |
| `context` | `any` | Пользовательский контекст. Можно сохранить в кнопке и получить через `getContext()`. По умолчанию `null` |
| `disabled` | `boolean` | Отключает кнопку при создании. По умолчанию `false` |
| `onclick` | `Function` | Обработчик клика. Получает объект кнопки и событие |
| `events` | `object` | Обработчики DOM-событий: ключ — имя события, значение — функция |
| `menu` | `MenuOptions` | Параметры меню из `main.popup`. Если передать пункты меню, кнопка откроет меню по клику |
| `props` | `object` | HTML-атрибуты кнопки |
| `dataset` | `object` | `data-*`-атрибуты. Ключ передается без префикса `data-`, значение `null` удаляет атрибут |
| `className` | `string` | Дополнительные CSS-классы |
| `tag` | `ButtonTag` | HTML-тег: `BUTTON`, `LINK`, `SUBMIT`, `INPUT`, `DIV`. Если передан `link`, тег становится ссылкой. По умолчанию `BUTTON` |
| `link` | `string` | Адрес для кнопки-ссылки. Работает только с тегом `ButtonTag.LINK` |
| `dropdown` | `boolean` | Визуальный признак выпадающего меню. Если передано меню, включается автоматически |
| `wide` | `boolean` | Растягивает кнопку по доступной ширине. По умолчанию `false` |

Оформление:

| Параметр | Тип | Описание |
| --- | --- | --- |
| `size` | `ButtonSize` | Размер: `EXTRA_LARGE`, `LARGE`, `MEDIUM`, `SMALL`, `EXTRA_SMALL`, `EXTRA_EXTRA_SMALL`. По умолчанию `null` |
| `color` | `ButtonColor` | Цветовой вариант кнопки. По умолчанию `null` |
| `icon` | `ButtonIcon` или строка | Иконка. Для стандартных иконок — `ButtonIcon`, для `ui.icon-set.api.core` — строковый идентификатор |
| `collapsedIcon` | `ButtonIcon` | Иконка для свернутой кнопки |
| `iconPosition` | `left`, `right` | Положение иконки относительно текста. По умолчанию `left` |
| `state` | `ButtonState` | Состояние кнопки. По умолчанию `null` |
| `maxWidth` | `number` | Максимальная ширина в пикселях |
| `noCaps` | `boolean` | Отключает преобразование текста в верхний регистр. По умолчанию `false`, для Air-кнопки — `true` |
| `round` | `boolean` | Делает кнопку круглой. По умолчанию `false` |
| `dependOnTheme` | `boolean` | Оформление, зависящее от темы интерфейса. По умолчанию `false` |

Кнопка-ссылка: передайте `link`, класс сам установит тег ссылки. Если вызвать `setLink()` у кнопки с другим тегом, JavaScript-класс выбросит ошибку.

Кнопки с тегами `ButtonTag.INPUT` и `ButtonTag.SUBMIT` не поддерживают иконку и счетчик. Для кнопки с иконкой или счетчиком используйте обычный `button` или ссылку.

## Пример

```js
import { Button, ButtonColor } from 'ui.buttons';

const openButton = new Button({
    text: 'Открыть карточку',
    color: ButtonColor.LINK,
    link: '/crm/deal/details/42/',
});
```

## Антипаттерны

### ❌ Иконка или счетчик на кнопке INPUT/SUBMIT
```js
// ПЛОХО
const button = new Button({
    text: 'Отправить',
    tag: ButtonTag.SUBMIT,
    icon: ButtonIcon.SEND,
    counter: 3,
});
```
**Почему плохо:** теги `INPUT` и `SUBMIT` не поддерживают иконку и счетчик — они не отобразятся.
**Как надо:** использовать `button` или ссылку, если нужны иконка и счетчик.

### ❌ setLink() на кнопке с тегом BUTTON
```js
// ПЛОХО
const button = new Button({ text: 'Открыть' });
button.setLink('/crm/deal/details/42/');
```
**Почему плохо:** метод `setLink()` работает только для кнопки с тегом `ButtonTag.LINK`, иначе класс выбрасывает ошибку.
**Как надо:** передавать `link` в конструктор — тег ссылки установится автоматически.

### ❌ Свой цвет вместо константы
```js
// ПЛОХО
const button = new Button({ text: 'Сохранить', color: '#2fc6f6' });
```
**Почему плохо:** `color` ожидает значение из `ButtonColor`, произвольная строка не даст системного оформления и состояний наведения.
**Как надо:** передавать `ButtonColor.PRIMARY` и другие константы набора.

## Чек-лист

- [ ] `link` передан в конструктор, а не через `setLink()` у кнопки `BUTTON`?
- [ ] Кнопки `INPUT` и `SUBMIT` не получили `icon` и `counter`?
- [ ] `color` задан константой `ButtonColor`, а не произвольным HEX?
- [ ] `dataset` передан без префикса `data-`?
- [ ] `tag` входит в поддерживаемые значения?

## Связанные разделы

- @docs/ui/controls/buttons-overview.md — создание кнопки и выбор API.
- @docs/ui/controls/buttons-colors.md — значения `ButtonColor`.
- @docs/ui/controls/buttons-air-design.md — Air Design и счетчики.
- @docs/ui/controls/buttons-menu.md — меню кнопки.
