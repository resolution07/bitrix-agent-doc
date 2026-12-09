---
title: "Иконка из JavaScript: класс Icon"
description: "Создание иконки через Icon из ui.icon-set.api.core: параметры icon, size, color, hoverMode, responsive, методы setColor и проверка Icon.isValid."
ai_summary: "Icon создают с обязательным icon из набора, size по умолчанию 24px, color принимает CSS-цвет или токен. hoverMode задает IconHoverMode.DEFAULT или ALT, responsive растягивает иконку по контейнеру. Методы изменения вызывают после render(), параметры проверяют через Icon.isValid."
tags: [bitrix, ui, icons, javascript, api]
---

# Иконка из JavaScript: класс Icon

## Описание

Чтобы создать иконку, импортируйте `Icon` и объект с именами иконок, создайте экземпляр с именем иконки в параметре `icon`, получите DOM-узел через `render()` и добавьте его на страницу. Если нужно сразу вывести иконку в контейнер, используйте `renderTo(node)`.

Методы изменения применяются к уже созданному DOM-узлу: сначала вызовите `render()` или `renderTo()`, затем меняйте параметры. Если вызвать их раньше, у экземпляра еще нет элемента на странице.

## Границы

- Покрывает: класс `Icon` из `ui.icon-set.api.core` — параметры `icon`, `size`, `color`, `hoverMode`, `responsive`, методы `render()`, `renderTo()`, `setColor()`, `Icon.isValid()`.
- Не покрывает: Vue-компонент `BIcon`, вывод иконки через HTML и CSS.
- Смежное — `@docs/ui/icons/connection.md`, `@docs/ui/icons/icon-sets.md`, `@docs/ui/icons/vue.md`.

## Как выбрать

- Если иконку нужно сразу вставить в контейнер — `renderTo(node)`; если получить узел — `render()`.
- Если параметры приходят извне — проверяйте их через `Icon.isValid()` или `Icon.validateParams()`.

## Параметры

- `icon` — обязательное имя иконки из экспортируемого набора: `Outline.CHECK_L`, `Main.PERSON`, `Actions.PENCIL_DRAW`.
- `size` — размер в пикселях. Если параметр не передан или значение меньше либо равно `0`, используется базовый размер набора `24px`.
- `color` — CSS-цвет или дизайн-токен, например `var(--ui-color-base-70)` или `#525c69`.
- `hoverMode` — режим изменения цвета при наведении и нажатии: `IconHoverMode.DEFAULT` или `IconHoverMode.ALT`.
- `responsive` — иконка занимает размер родительского контейнера.

Методы:

- `render()` — возвращает DOM-узел иконки.
- `renderTo(node)` — сразу выводит иконку в контейнер.
- `setColor(color)` — меняет цвет.
- `setHoverMode(hoverMode)` — включает режим наведения.
- `setResponsive(responsive)` — переключает адаптивный размер.

Статические методы: `Icon.validateParams(params)` возвращает `null` или строку с ошибкой, `Icon.isValid(params)` возвращает `true`, если ошибок нет.

## Пример

```js
import { Icon, Outline } from 'ui.icon-set.api.core';
import 'ui.icon-set.outline';

const icon = new Icon({
    icon: Outline.CHECK_L,
    size: 24,
    color: '#2fc6f6',
});

document.getElementById('icon-container').append(icon.render());
```

```js
import { Icon, IconHoverMode, Main } from 'ui.icon-set.api.core';
import 'ui.icon-set.main';

const icon = new Icon({
    icon: Main.SEARCH_1,
    size: 32,
    color: 'var(--ui-color-base-60)',
    hoverMode: IconHoverMode.DEFAULT,
});
```

```js
import { Icon, Outline } from 'ui.icon-set.api.core';

const params = {
    icon: Outline.CHECK_L,
    size: 20,
};

if (Icon.isValid(params))
{
    const icon = new Icon(params);
}
```

## Антипаттерны

### ❌ Строка вместо имени из набора
```js
// ПЛОХО
new Icon({ icon: 'check-l' });
```
**Почему плохо:** параметр ожидает значение из объекта набора, а не CSS-модификатор; иконка не отрисуется.
**Как надо:** передавать `Outline.CHECK_L`.

### ❌ Изменение параметров до `render()`
```js
// ПЛОХО
const icon = new Icon({ icon: Outline.SETTINGS });
icon.setColor('var(--ui-color-accent-main-primary)');
container.append(icon.render());
```
**Почему плохо:** сеттеры работают с уже созданным узлом, до отрисовки элемента нет.
**Как надо:** вызывать `setColor()` после `render()` или передавать цвет в конструкторе.

### ❌ Цвет для иконок `Disk` и `DiskCompact`
```js
// ПЛОХО
new Icon({ icon: Disk.PDF, color: '#ff0000' });
```
**Почему плохо:** у иконок `Disk` и `DiskCompact` фиксированные цвета, параметр `color` для них не применяется.
**Как надо:** использовать эти наборы как есть, а цветовые иконки брать из `Outline` или `Solid`.

## Чек-лист

- [ ] В `icon` передано значение из объекта набора, а не строка?
- [ ] Сеттеры вызываются после `render()` или `renderTo()`?
- [ ] Для иконок `Disk` и `DiskCompact` цвет не задается?
- [ ] Подключено CSS-расширение используемого набора?
- [ ] `responsive` не сочетается с фиксированным размером?

## Связанные разделы

- @docs/ui/icons/connection.md — подключение библиотеки.
- @docs/ui/icons/icon-sets.md — наборы иконок.
- @docs/ui/icons/vue.md — компонент `BIcon` для Vue.
