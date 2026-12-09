---
title: "Метка во Vue: компонент Label"
description: "Vue-компонент метки из ui.system.label.vue: свойства value, size, style, icon, bordered, обновление уже созданной метки при изменении свойств."
ai_summary: "Vue-компонент метки доступен в ui.system.label.vue и в пространстве Vue расширения ui.system.label. Его свойства соответствуют параметрам Label, для рамки используется bordered, а при изменении свойств компонент обновляет уже созданную метку."
tags: [bitrix, ui, label, vue, javascript]
---

# Метка во Vue: компонент Label

## Описание

Vue-компонент доступен через пространство `Vue` расширения `ui.system.label`. Отдельное расширение `ui.system.label.vue` подключает тот же Vue-компонент и зависит от `ui.system.label`.

Свойства Vue-компонента соответствуют параметрам класса `Label`. Для рамки используется `bordered`. При изменении свойств компонент обновляет уже созданную метку, поэтому пересоздавать компонент не нужно.

Если Vue-компонент используется на странице, загрузите расширение из PHP или импортируйте его в модульном JavaScript.

## Границы

- Покрывает: Vue-компонент `Label` из `ui.system.label.vue` — свойства `value`, `size`, `style`, `icon`, `bordered`.
- Не покрывает: JS-класс `Label` и его методы, серверную сборку метки.
- Смежное — `@docs/ui/system/label.md`; работа с Vue 3 — `@docs/advanced/vue/bitrixvue-overview.md`.

## Параметры

- `value` — текст метки.
- `size` — значение из `LabelSize`.
- `style` — значение из `LabelStyle`.
- `icon` — значение из `LabelIcon`.
- `bordered` — внутренняя рамка.

Расширение `ui.system.label.vue` зависит от `ui.system.label`, поэтому константы размера, стиля и иконки импортируйте из базового расширения `ui.system.label`.

## Пример

```php
\Bitrix\Main\UI\Extension::load('ui.system.label.vue');
```

```javascript
import { LabelSize, LabelStyle, LabelIcon } from 'ui.system.label';
import { Label as UiLabel } from 'ui.system.label.vue';

export const ExampleComponent = {
    components: {
        UiLabel,
    },
    setup() {
        return {
            LabelSize,
            LabelStyle,
            LabelIcon,
        };
    },
    template: `
        <UiLabel
            value="Готово"
            :size="LabelSize.MD"
            :style="LabelStyle.TINTED_SUCCESS"
            :icon="LabelIcon.CHECK"
            bordered
        />
    `,
};
```

## Антипаттерны

### ❌ Импорт констант из `ui.system.label.vue`
```js
// ПЛОХО
import { LabelSize, LabelStyle } from 'ui.system.label.vue';
```
**Почему плохо:** расширение `.vue` подключает компонент, а константы объявлены в базовом `ui.system.label`; импорт может не содержать нужных значений.
**Как надо:** импортировать `LabelSize`, `LabelStyle` и `LabelIcon` из `ui.system.label`.

### ❌ Текстовая метка вместе с `icon`
```js
// ПЛОХО
<UiLabel value="Готово" :icon="LabelIcon.CHECK" />
```
**Почему плохо:** при `icon` метка переходит в режим квадратной иконки и не показывает текст.
**Как надо:** использовать либо `value`, либо `icon`, не оба сразу.

### ❌ Строковое значение стиля
```js
// ПЛОХО
<UiLabel value="Новый" style="tinted" />
```
**Почему плохо:** компонент ожидает значение из `LabelStyle`, строка может не примениться.
**Как надо:** передавать `:style="LabelStyle.TINTED"`.

## Чек-лист

- [ ] Импортируются ли `LabelSize`, `LabelStyle`, `LabelIcon` из `ui.system.label`?
- [ ] Не передаются ли `value` и `icon` одновременно?
- [ ] Передается ли рамка через `bordered`, а не `border`?
- [ ] Передается ли стиль константой `LabelStyle`, а не строкой?
- [ ] Загружено ли расширение `ui.system.label.vue` для страницы с Vue?

## Связанные разделы

- @docs/ui/system/label.md — параметры и стили метки.
- @docs/ui/system/label-php.md — серверная сборка метки.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue 3.
