---
title: "Иконки ui.icon-set: подключение"
description: "Подключение библиотеки иконок ui.icon-set: загрузка ui.icon-set.api.core и CSS-расширения набора из PHP, импорт в модульном JavaScript."
ai_summary: "ui.icon-set — библиотека иконок Bitrix Framework. Для JavaScript загружают ui.icon-set.api.core и CSS-расширение нужного набора, например ui.icon-set.outline. Без CSS-расширения иконка не отобразится. В модульном коде импортируют Icon, объект набора и сам CSS-набор."
tags: [bitrix, ui, icons, javascript, extensions]
---

# Иконки ui.icon-set: подключение

## Описание

`ui.icon-set` — библиотека иконок для интерфейсов Bitrix Framework. Иконки разделены на наборы по назначению и стилю. Для отображения набора нужно подключить соответствующее CSS-расширение с классами и стилями, например `ui.icon-set.outline` для `Outline`.

Способ вывода иконки выбирают по сценарию:

- `Icon` из `ui.icon-set.api.core` — когда иконку нужно создать из обычного JavaScript, добавить DOM-узел в интерфейс, задать размер, цвет или режим наведения.
- `BIcon` из `ui.icon-set.api.vue` — когда иконку нужно вывести в Vue-шаблоне и настроить через свойства.
- HTML-элемент с CSS-классами — когда иконка не требует управления из JavaScript.

## Границы

- Покрывает: библиотеку `ui.icon-set`, расширения `ui.icon-set.api.core` и `ui.icon-set.api.vue`, подключение CSS-расширения набора из PHP и модульного JavaScript.
- Не покрывает: параметры класса `Icon` и Vue-компонента `BIcon`, каталоги имен иконок.
- Смежное — `@docs/ui/icons/js-icon.md`, `@docs/ui/icons/icon-sets.md`, `@docs/ui/icons/html.md`.

## Как выбрать

- Если иконка создается из JavaScript — `Icon`; если в Vue-шаблоне — `BIcon`.
- Если управление из кода не нужно — HTML-элемент с CSS-классами набора.

## Параметры

- `ui.icon-set.api.core` — класс `Icon`, режим наведения `IconHoverMode` и объекты с именами иконок.
- `ui.icon-set.api.vue` — Vue-компонент `BIcon` и те же объекты с именами иконок.
- `ui.icon-set.outline`, `ui.icon-set.main`, `ui.icon-set.actions` и другие CSS-расширения — классы и стили конкретного набора.

Для `Icon` и `BIcon` используют одни и те же CSS-расширения наборов.

## Пример

Подключение из PHP:

```php
\Bitrix\Main\UI\Extension::load([
    'ui.icon-set.api.core',
    'ui.icon-set.outline',
]);
```

Модульный JavaScript:

```js
import { Icon, Outline } from 'ui.icon-set.api.core';
import 'ui.icon-set.outline';
```

Для Vue:

```js
import { BIcon, Outline } from 'ui.icon-set.api.vue';
import 'ui.icon-set.outline';
```

## Антипаттерны

### ❌ Импорт только API без CSS-расширения
```js
// ПЛОХО
import { Icon, Outline } from 'ui.icon-set.api.core';
```
**Почему плохо:** без CSS-расширения с нужным набором иконка не отобразится: классы и стили набора не загружены.
**Как надо:** добавлять `import 'ui.icon-set.outline'` (или другое расширение набора).

### ❌ Подключение всех наборов «на всякий случай»
```php
// ПЛОХО
\Bitrix\Main\UI\Extension::load(['ui.icon-set.api.core', 'ui.icon-set.main', 'ui.icon-set.solid', 'ui.icon-set.outline']);
```
**Почему плохо:** каждый набор добавляет CSS в страницу, хотя используется один-два набора.
**Как надо:** подключать только те CSS-расширения, из которых берутся иконки.

## Чек-лист

- [ ] Вместе с API подключено CSS-расширение нужного набора?
- [ ] Подключены только те наборы, из которых берутся иконки?
- [ ] Для `Icon` и `BIcon` используется одно и то же CSS-расширение набора?
- [ ] Расширения загружены через `Extension::load()` или `import`?

## Связанные разделы

- @docs/ui/icons/js-icon.md — создание иконки классом `Icon`.
- @docs/ui/icons/icon-sets.md — наборы иконок и их CSS-расширения.
- @docs/ui/icons/html.md — вывод иконки через HTML и CSS.
- @docs/framework/extensions/extension-usage.md — подключение расширений.
