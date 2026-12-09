---
title: "Наборы иконок и их CSS-расширения"
description: "Справочник наборов ui.icon-set: Actions, Main, Social, ContactCenter, CRM, Editor, Animated, Outline, Solid, Disk, DiskCompact, SmallOutline и их назначение."
ai_summary: "ui.icon-set.api.core экспортирует объекты Actions, Main, Social, ContactCenter, CRM, Editor, Animated, Outline, Solid, Disk, DiskCompact и SmallOutline. Каждому набору соответствует CSS-расширение, например ui.icon-set.actions. Иконки Disk и DiskCompact имеют фиксированные цвета."
tags: [bitrix, ui, icons, reference, css]
---

# Наборы иконок и их CSS-расширения

## Описание

`ui.icon-set.api.core` экспортирует несколько объектов с именами иконок. Набор выбирают по назначению и стилю иконки: действия интерфейса, продуктовые иконки, контурные или залитые варианты, типы файлов.

Для каждого набора нужно подключить свое CSS-расширение. Имя иконки в объекте совпадает с CSS-модификатором без начального `--`: `Outline.CHECK_L` соответствует классу `--check-l`.

## Границы

- Покрывает: наборы `Actions`, `Main`, `Social`, `ContactCenter`, `CRM`, `Editor`, `Animated`, `Outline`, `Solid`, `Disk`, `DiskCompact`, `SmallOutline` и их CSS-расширения.
- Не покрывает: подключение библиотеки, параметры класса `Icon`, каталоги имен иконок.
- Смежное — `@docs/ui/icons/connection.md`, `@docs/ui/icons/js-icon.md`.

## Как выбрать

- Если нужны типовые действия — `Actions`; если продуктовые сущности — `Main`; если контурный стиль — `Outline`.
- Если нужны типы файлов — `Disk` или `DiskCompact`; если акцентные состояния — `Solid`.

## Параметры

| Экспорт | CSS-расширение | Когда использовать |
|---|---|---|
| `Actions` | `ui.icon-set.actions` | Действия интерфейса: стрелки, обновление, редактирование, воспроизведение |
| `Main` | `ui.icon-set.main` | Основные продуктовые иконки: пользователи, файлы, коммуникации, CRM, задачи |
| `Social` | `ui.icon-set.social` | Социальные сети и внешние каналы |
| `ContactCenter` | `ui.icon-set.contact-center` | Иконки контакт-центра |
| `CRM` | `ui.icon-set.crm` | CRM-объекты и сценарии |
| `Editor` | `ui.icon-set.editor` | Действия текстового редактора |
| `Animated` | `ui.icon-set.animated` | Анимированные индикаторы |
| `Outline` | `ui.icon-set.outline` | Контурные иконки |
| `Solid` | `ui.icon-set.solid` | Залитые иконки |
| `Disk` | `ui.icon-set.disk` | Цветные иконки типов файлов Диска |
| `DiskCompact` | `ui.icon-set.disk` | Компактные цветные иконки типов файлов Диска |
| `SmallOutline` | `ui.icon-set.small-outline` | Малые контурные иконки |

Каталоги имен по наборам: `@docs/ui/icons/catalog/actions.md`, `main.md`, `outline.md`, `solid.md`, `extra.md`, `disk.md`, `small-outline.md`.

## Пример

```js
import { Icon, Actions, Disk } from 'ui.icon-set.api.core';
import 'ui.icon-set.actions';
import 'ui.icon-set.disk';

const editIcon = new Icon({
    icon: Actions.PENCIL_DRAW,
});

const pdfIcon = new Icon({
    icon: Disk.PDF,
});
```

## Антипаттерны

### ❌ Иконка из набора без его CSS-расширения
```js
// ПЛОХО
import { Icon, CRM } from 'ui.icon-set.api.core';
```
**Почему плохо:** имена импортируются, но классы набора не загружены, поэтому иконка останется пустым блоком.
**Как надо:** добавлять `import 'ui.icon-set.crm'`.

### ❌ Перекрашивание иконок типов файлов
```js
// ПЛОХО
new Icon({ icon: Disk.PDF, color: 'var(--ui-color-base-90)' });
```
**Почему плохо:** у `Disk` и `DiskCompact` фиксированные цвета, `color` не применяется — результат не изменится.
**Как надо:** использовать эти наборы для типов файлов и не задавать им цвет.

### ❌ Смешивание стилей в одном интерфейсе
```js
// ПЛОХО
// в одном тулбаре Outline.CHECK_L, Solid.CHECK и Main.PERSON
```
**Почему плохо:** разные стили (контур, заливка, продуктовая метафора) дают визуальный шум и несогласованный интерфейс.
**Как надо:** выбирать один стиль для однотипных действий, например `Outline` для тулбара.

## Чек-лист

- [ ] Для выбранного набора подключено его CSS-расширение?
- [ ] Стиль иконок един для однотипных действий в интерфейсе?
- [ ] Для `Disk` и `DiskCompact` цвет не задается?
- [ ] Имена иконок берутся из объекта набора, а не из строк?

## Связанные разделы

- @docs/ui/icons/connection.md — подключение библиотеки.
- @docs/ui/icons/js-icon.md — создание иконки.
- @docs/ui/icons/html.md — вывод через CSS-классы.
