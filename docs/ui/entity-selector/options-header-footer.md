---
title: "Параметры заголовка и футера"
description: "HeaderOptions и FooterOptions: content, containerClass, containerStyles, getOption и переопределение getContent или render."
ai_summary: "HeaderOptions и FooterOptions передают параметры классу заголовка или футера. DefaultHeader и DefaultFooter принимают content, containerClass и containerStyles. Класс на основе DefaultHeader или DefaultFooter переопределяет getContent(), на основе BaseHeader или BaseFooter — render(). header и footer принимают строку, DOM-узел, массив узлов или класс."
tags: [bitrix, ui, entity-selector, options, header, footer, javascript]
---

# Параметры заголовка и футера

## Описание

`HeaderOptions` и `FooterOptions` — объекты с параметрами, которые получает класс заголовка или футера. Собственные параметры класса читаются через `getOption()`.

Строку в `content`, `header` или `footer` используйте для доверенной статической разметки. Если содержимое зависит от пользовательского ввода, создавайте DOM-узел и передавайте пользовательский текст как текстовое содержимое, а не как HTML-строку.

## Границы

- Покрывает: `HeaderOptions` и `FooterOptions` — `content`, `containerClass`, `containerStyles`, `getOption()`, переопределение `getContent()` и `render()`.
- Не покрывает: классы `DefaultHeader` и `BaseFooter` целиком, футер вкладки и диалога.
- Смежное — `@docs/ui/entity-selector/options.md`: общие параметры.
- Смежное — `@docs/ui/entity-selector/dialog-footer.md`: варианты футера.

## Как выбрать

- Если нужен стандартный контейнер — наследуйте `DefaultHeader` или `DefaultFooter`.
- Если нужна своя разметка блока — наследуйте `BaseHeader` или `BaseFooter`.

## Параметры

Для `DefaultHeader` и `DefaultFooter` доступны параметры:

| Параметр | Тип | Описание |
| --- | --- | --- |
| `content` | `string`, `HTMLElement` или `HTMLElement[]` | Содержимое заголовка или футера |
| `containerClass` | `string` | CSS-класс контейнера |
| `containerStyles` | `Object` | CSS-стили контейнера |

Пользовательский класс заголовка или футера наследуйте от `DefaultHeader`, `DefaultFooter`, `BaseHeader` или `BaseFooter`. В классе на основе `DefaultHeader` или `DefaultFooter` переопределите `getContent()`. В классе на основе `BaseHeader` или `BaseFooter` переопределите `render()`.

`header` и `footer` принимают строку, DOM-узел, массив DOM-узлов или класс. Если передан класс, параметры из `headerOptions` или `footerOptions` доступны через метод `getOption()`.

## Пример

```js
class ProjectFooter extends DefaultFooter
{
    getContent()
    {
        return this.getOption('label', 'Создать проект');
    }
}

const dialog = new Dialog({
    targetNode: button,
    footer: ProjectFooter,
    footerOptions: {
        label: 'Добавить проект',
    },
});
```

Заголовок на основе `DefaultHeader`:

```js
import { DefaultHeader } from 'ui.entity-selector';

class ProjectHeader extends DefaultHeader
{
    getContent()
    {
        return this.getOption('title', 'Выберите проект');
    }
}

const dialog = new Dialog({
    targetNode: button,
    header: ProjectHeader,
    headerOptions: {
        title: 'Проекты',
    },
});
```

## Антипаттерны

### ❌ HTML-строка с пользовательским текстом
```js
// ПЛОХО: значение из формы вставляется в разметку
header: `<span>${userName}</span>`
```
**Почему плохо:** строка вставляется как HTML. Пользовательское значение может содержать теги и обработчики, что приводит к XSS.
**Как надо:** создавать DOM-узел через `Tag.render` и передавать текст как текстовое содержимое.

### ❌ Свои параметры минуя `getOption()`
```js
// ПЛОХО: параметры из footerOptions не попадут в свойство
class ProjectFooter extends DefaultFooter
{
    getContent()
    {
        return this.label;
    }
}
```
**Почему плохо:** `footerOptions` не копируются в свойства класса. Значение нужно читать через `getOption()`.
**Как надо:** вызывать `this.getOption('label', 'по умолчанию')`.

### ❌ `render()` в наследнике `DefaultHeader`

```js
class ProjectHeader extends DefaultHeader
{
    render()
    {
        return Tag.render`<div>${this.getOption('title')}</div>`;
    }
}
```
**Почему плохо:** стандартный класс уже строит контейнер и содержимое; полная замена `render()` дублирует его логику.
**Как надо:** переопределять `getContent()` в наследниках `DefaultHeader` и `DefaultFooter`.

## Чек-лист

- [ ] Пользовательский текст передается DOM-узлом, а не HTML-строкой?
- [ ] Свои параметры читаются через `getOption()`?
- [ ] Наследник `DefaultHeader` или `DefaultFooter` переопределяет `getContent()`?
- [ ] `render()` переопределяется только в наследниках `Base*`?

## Связанные разделы

- @docs/ui/entity-selector/options.md — общие параметры.
- @docs/ui/entity-selector/dialog-footer.md — варианты футера.
- @docs/ui/entity-selector/dialog-stub-header-footer.md — классы заголовков и футеров.
