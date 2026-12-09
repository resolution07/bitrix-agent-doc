---
title: "Иконка во Vue: компонент BIcon"
description: "Vue-компонент BIcon из ui.icon-set.api.vue: свойства name, size, color, hoverable, hoverableAlt и responsive, подключение набора из PHP и импорт."
ai_summary: "BIcon выводит иконку в Vue-шаблоне. Обязательное свойство name принимает значение из набора, size не используется при responsive, color принимает токен или CSS-цвет. hoverable включает основной режим наведения, hoverableAlt — альтернативный. Событий и слотов у компонента нет."
tags: [bitrix, ui, icons, vue, javascript]
---

# Иконка во Vue: компонент BIcon

## Описание

Для Vue-шаблонов иконку выводит компонент `BIcon` из расширения `ui.icon-set.api.vue`. Передайте в `name` значение из набора иконок и подключите CSS-расширение этого набора.

`ui.icon-set.api.vue` реэкспортирует наборы из `ui.icon-set.api.core`, поэтому для `BIcon` используют те же CSS-расширения, что и для класса `Icon`. `BIcon` настраивается только через свойства: событий и слотов компонент не описывает.

## Границы

- Покрывает: Vue-компонент `BIcon` из `ui.icon-set.api.vue` — свойства `name`, `size`, `color`, `hoverable`, `hoverableAlt`, `responsive`.
- Не покрывает: класс `Icon` для обычного JavaScript, вывод иконки через HTML и CSS.
- Смежное — `@docs/ui/icons/connection.md`, `@docs/ui/icons/js-icon.md`.

## Как выбрать

- Если нужен фиксированный размер — задавайте `size`; если размер по контейнеру — `responsive`.
- Если нужен основной режим наведения — `hoverable`; если альтернативный — только `hoverableAlt`.

## Параметры

| Свойство | Тип | По умолчанию | Описание |
|---|---|---|---|
| `name` | `String` | Нет | Обязательное имя иконки. Передавайте значение из `Actions`, `Main`, `Social`, `ContactCenter`, `CRM`, `Editor`, `Animated`, `Outline`, `Solid`, `Disk`, `DiskCompact` или `SmallOutline` |
| `size` | `Number` | `null` | Размер иконки в пикселях. Не используется, если `responsive` равен `true` |
| `color` | `String` | `null` | Цвет иконки. Передавайте CSS-цвет или дизайн-токен, например `var(--ui-color-base-70)` |
| `hoverable` | `Boolean` | `false` | Включает основной режим изменения цвета при наведении |
| `hoverableAlt` | `Boolean` | `false` | Включает альтернативный режим изменения цвета при наведении. Если `hoverable` тоже равен `true`, применяется основной режим |
| `responsive` | `Boolean` | `false` | Растягивает иконку до размера родительского контейнера |

## Пример

```php
\Bitrix\Main\UI\Extension::load([
    'ui.icon-set.api.vue',
    'ui.icon-set.outline',
]);
```

```js
import { BIcon, Outline } from 'ui.icon-set.api.vue';
import 'ui.icon-set.outline';

export const ExampleComponent = {
    components: {
        BIcon,
    },
    setup()
    {
        return {
            Outline,
        };
    },
    template: `
        <BIcon
            :name="Outline.CHECK_L"
            :size="24"
            color="var(--ui-color-base-70)"
        />
    `,
};
```

## Антипаттерны

### ❌ `size` вместе с `responsive`
```js
// ПЛОХО
<BIcon :name="Outline.CHECK_L" :size="48" responsive />
```
**Почему плохо:** при `responsive: true` размер задает родительский контейнер, а `size` игнорируется.
**Как надо:** выбирать один способ: фиксированный `size` или `responsive` с размером контейнера.

### ❌ Строковое имя иконки вместо значения набора
```js
// ПЛОХО
<BIcon name="check-l" />
```
**Почему плохо:** `name` ожидает значение из объекта набора, а не CSS-модификатор.
**Как надо:** передавать `:name="Outline.CHECK_L"`.

### ❌ Расчет на событие клика от `BIcon`
```js
// ПЛОХО
<BIcon :name="Outline.TRASHCAN" @click="remove" />
```
**Почему плохо:** компонент не описывает события, а иконка не интерактивный элемент — нажатие с клавиатуры недоступно.
**Как надо:** оборачивать иконку в кнопку и вешать обработчик на нее.

## Чек-лист

- [ ] `name` получает значение из объекта набора, а не строку?
- [ ] `size` не задан вместе с `responsive`?
- [ ] CSS-расширение набора подключено?
- [ ] Обработчик клика навешен на кнопку-обертку, а не на `BIcon`?

## Связанные разделы

- @docs/ui/icons/connection.md — подключение библиотеки.
- @docs/ui/icons/js-icon.md — класс `Icon` для обычного JavaScript.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue 3.
