---
title: "Классы заглушек, заголовков и футеров"
description: "BaseStub и DefaultStub, BaseHeader и DefaultHeader, BaseFooter и DefaultFooter: render, getContent, stubOptions и параметры контейнера."
ai_summary: "BaseStub, BaseHeader и BaseFooter требуют переопределить render(); DefaultStub, DefaultHeader и DefaultFooter строят стандартный контейнер и дают переопределить getContent(). DefaultStub принимает stubOptions с title, subtitle, icon, iconOpacity и arrow. Пользовательские параметры читают через getOption()."
tags: [bitrix, ui, entity-selector, dialog, stub, header, footer, javascript]
---

# Классы заглушек, заголовков и футеров

## Описание

Диалог, вкладка и поисковая вкладка используют три пары классов: заглушки, заголовки и футеры. Базовый класс задает контейнер и жизненный цикл, стандартный — готовую разметку, которую можно частично переопределить.

Выбирайте уровень настройки по задаче:

- `DefaultStub` — изменить текст, иконку или стрелку стандартной заглушки через `stubOptions`;
- `BaseStub` — полностью своя разметка заглушки;
- `DefaultHeader` / `DefaultFooter` — оставить стандартный контейнер и заменить содержимое;
- `BaseHeader` / `BaseFooter` — полностью своя разметка.

## Границы

- Покрывает: пары `BaseStub`/`DefaultStub`, `BaseHeader`/`DefaultHeader`, `BaseFooter`/`DefaultFooter`, `stubOptions`, `render()` и `getContent()`.
- Не покрывает: `HeaderOptions`, `FooterOptions` и футер диалога или вкладки.
- Смежное — `@docs/ui/entity-selector/dialog-footer.md`: футер диалога.
- Смежное — `@docs/ui/entity-selector/options-header-footer.md`: `HeaderOptions` и `FooterOptions`.

## Как выбрать

- Если нужно изменить текст или иконку — наследуйте `DefaultStub` и используйте `stubOptions`.
- Если нужна своя разметка заглушки — наследуйте `BaseStub` и переопределите `render()`.

## Параметры

**BaseStub / DefaultStub**

| Метод | Что делает |
| --- | --- |
| `render()` | Строит содержимое заглушки. Базовая реализация выбрасывает исключение |
| `getTab()` | Возвращает вкладку заглушки |
| `isAutoShow()` | Заглушка показывается автоматически при пустом списке |
| `show()` / `hide()` | Показывает и скрывает заглушку |
| `getOptions()` / `getOption(option, defaultValue)` | Параметры заглушки |

Параметры `stubOptions`:

| Параметр | Что делает |
| --- | --- |
| `title` | Заголовок заглушки. По умолчанию используется заголовок вкладки |
| `subtitle` | Подзаголовок заглушки |
| `icon` | Иконка заглушки. По умолчанию используется иконка вкладки |
| `iconOpacity` | Прозрачность иконки от `0` до `100` |
| `arrow` | Показывает стрелку к активному футеру, если он есть |

**BaseHeader / DefaultHeader и BaseFooter / DefaultFooter**

| Метод | Что делает |
| --- | --- |
| `getDialog()` | Возвращает диалог |
| `getTab()` | Возвращает вкладку или `null`, если блок общий для диалога |
| `show()` / `hide()` | Показывает и скрывает блок |
| `getOptions()` / `getOption(option, defaultValue)` | Параметры блока |
| `getContainer()` | DOM-контейнер блока |
| `render()` | Строит содержимое. Базовая реализация выбрасывает исключение |
| `getContent()` / `setContent(content)` | Содержимое стандартного блока |

## Пример

```js
const dialog = new Dialog({
    targetNode: button,
    tabs: [
        {
            id: 'projects',
            title: 'Проекты',
            stub: true,
            stubOptions: {
                title: 'Проекты не найдены',
                subtitle: 'Создайте проект или измените фильтр',
                arrow: true,
            },
            footer: '<span class="ui-selector-footer-link ui-selector-footer-link-add">Создать проект</span>',
        },
    ],
});
```

## Антипаттерны

### ❌ `render()` без возвращаемого DOM-узла
```js
// ПЛОХО: базовый метод выбрасывает исключение
class MyStub extends BaseStub {}
```
**Почему плохо:** `BaseStub`, `BaseHeader` и `BaseFooter` не содержат готовой разметки. Без переопределения `render()` диалог получит исключение.
**Как надо:** наследовать `DefaultStub`, `DefaultHeader` или `DefaultFooter` и переопределять `getContent()` либо реализовать `render()`.

### ❌ Свои параметры через свойства вместо `getOption()`

```js
class ProjectFooter extends DefaultFooter
{
    getContent()
    {
        return this.label;
    }
}
```
**Почему плохо:** параметры из `stubOptions`, `headerOptions` и `footerOptions` передаются в конструктор и доступны через `getOption()`.
**Как надо:** читать значения методом `getOption(name, defaultValue)`.

## Чек-лист

- [ ] У наследника `BaseStub`, `BaseHeader` или `BaseFooter` переопределен `render()`?
- [ ] Параметры читаются через `getOption()`, а не из свойств класса?
- [ ] Наследник `Default*` переопределяет `getContent()`, а не `render()`?
- [ ] Для пустой вкладки заданы `stubOptions.title` и `subtitle`?

## Связанные разделы

- @docs/ui/entity-selector/dialog-footer.md — футер диалога.
- @docs/ui/entity-selector/options-header-footer.md — `HeaderOptions` и `FooterOptions`.
- @docs/ui/entity-selector/dialog-tab-options.md — `stubOptions` вкладки.
