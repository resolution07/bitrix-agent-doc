---
title: "Скелетон во Vue: BLine и BCircle"
description: "Vue-компоненты скелетона из ui.system.skeleton.vue: свойства BLine width, height, radius и BCircle size, подключение расширения из PHP."
ai_summary: "Расширение ui.system.skeleton.vue дает компоненты BLine и BCircle (BCircle также доступен как Circle). BLine принимает width, height и radius, BCircle — size. Если width не передан, линия занимает 100% ширины контейнера. Расширение загружается из PHP или импортируется в модульном JS."
tags: [bitrix, ui, skeleton, vue, javascript]
---

# Скелетон во Vue: BLine и BCircle

## Описание

Для Vue-интерфейсов скелетон поставляется отдельным расширением `ui.system.skeleton.vue`. В нем доступны компоненты `BLine` и `BCircle`. Компонент `BCircle` также доступен под именем `Circle`.

Если Vue-компоненты используются на странице, загрузите расширение из PHP.

```php
\Bitrix\Main\UI\Extension::load('ui.system.skeleton.vue');
```

В модульном JavaScript импортируйте компоненты и зарегистрируйте их в объекте `components`.

```js
import { BLine, BCircle } from 'ui.system.skeleton.vue';

export const UserCardPlaceholder = {
    components: {
        BLine,
        BCircle,
    },
    template: `
        <div class="user-card-placeholder">
            <BCircle :size="40"/>
            <div class="user-card-placeholder__content">
                <BLine :width="180" :height="14" :radius="8"/>
                <BLine :width="120" :height="12" :radius="8"/>
            </div>
        </div>
    `,
};
```

## Границы

- Покрывает: расширение `ui.system.skeleton.vue` и компоненты `BLine` (`width`, `height`, `radius`) и `BCircle` (`size`).
- Не покрывает: функции `Line` и `Circle` в JavaScript, `renderSkeleton()`, обычные JS-интерфейсы.
- Смежное — `@docs/ui/system/skeleton.md`; работа с Vue 3 — `@docs/advanced/vue/bitrixvue-overview.md`.

## Как выбрать

- Если интерфейс на Vue — `BLine` и `BCircle` из `ui.system.skeleton.vue`.
- Если интерфейс на обычном JavaScript — `Line()` и `Circle()` из `ui.system.skeleton`.

## Параметры

- `BLine`
  - `width` — ширина в пикселях. Если не передан, линия занимает `100%` ширины контейнера.
  - `height` — высота в пикселях.
  - `radius` — радиус скругления в пикселях.
- `BCircle` (он же `Circle`)
  - `size` — размер круга в пикселях, по умолчанию `18px`.

Переданные значения применяются в пикселях, поэтому в шаблоне используйте привязку `:width`, `:height`, `:radius`, `:size`, а не строковые атрибуты.

## Пример

Заглушка карточки пользователя: круг аватара и две строки текста.

```js
import { BLine, BCircle } from 'ui.system.skeleton.vue';

export const UserCardPlaceholder = {
    components: {
        BLine,
        BCircle,
    },
    template: `
        <div class="user-card-placeholder">
            <BCircle :size="40"/>
            <div class="user-card-placeholder__content">
                <BLine :width="180" :height="14" :radius="8"/>
                <BLine :width="120" :height="12" :radius="8"/>
            </div>
        </div>
    `,
};
```

## Антипаттерны

### ❌ Размеры строкой без привязки
```html
<!-- ПЛОХО -->
<BLine width="180" height="14" radius="8"/>
```
**Почему плохо:** значения передаются как строки, а компонент ожидает числа в пикселях; часть размеров может примениться некорректно.
**Как надо:** использовать привязку: `<BLine :width="180" :height="14" :radius="8"/>`.

### ❌ Подключение только базового расширения для Vue
```php
// ПЛОХО
\Bitrix\Main\UI\Extension::load('ui.system.skeleton');
```
**Почему плохо:** базовое расширение не содержит Vue-компонентов, и `BLine`/`BCircle` не зарегистрируются.
**Как надо:** для Vue загружать `ui.system.skeleton.vue`.

## Чек-лист

- [ ] Используется ли привязка `:width`, `:height`, `:radius`, `:size`, а не строки?
- [ ] Загружено ли расширение `ui.system.skeleton.vue`, а не базовое?
- [ ] Задан ли `width` у `BLine`, если линия не должна занимать 100%?
- [ ] Задан ли `size` у `BCircle`, если нужен размер не 18px?
- [ ] Импортируются ли компоненты из `ui.system.skeleton.vue`?

## Связанные разделы

- @docs/ui/system/skeleton.md — функции `Line` и `Circle` для обычного JS.
- @docs/ui/system/skeleton-template.md — скелетон из HTML-шаблона.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue в Bitrix Framework.
