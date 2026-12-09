---
title: "Футер Dialog"
description: "Футер Dialog: HTML-строка, DOM-узел, массив узлов, футер вкладки и классы на основе DefaultFooter и BaseFooter, showDefaultFooter."
ai_summary: "footer принимает HTML-строку, DOM-узел, массив DOM-узлов или класс футера. Для статической разметки подходит строка, для обработчиков событий — Tag.render. Футер вкладки задают в TabOptions.footer, общий футер скрывают через showDefaultFooter: false. Классы наследуют DefaultFooter с getContent() или BaseFooter с render()."
tags: [bitrix, ui, entity-selector, dialog, footer, javascript]
---

# Футер Dialog

## Описание

`footer` добавляет футер диалога. В него можно передать HTML-строку, DOM-узел, массив DOM-узлов или класс футера. Футер появляется внизу диалога, под списком элементов.

Строку с HTML передавайте только для доверенной статической разметки. Если футер содержит пользовательские данные или обработчики событий, создавайте DOM-узел через `Tag.render` или используйте класс футера.

## Границы

- Покрывает: `footer` диалога — HTML-строку, DOM-узел, массив узлов, классы `DefaultFooter` и `BaseFooter`, `footerOptions`, `showDefaultFooter`.
- Не покрывает: `FooterOptions` и футер вкладки в `TabOptions`.
- Смежное — `@docs/ui/entity-selector/dialog-tab-options.md`: футер вкладки.
- Смежное — `@docs/ui/entity-selector/dialog-stub-header-footer.md`: `BaseFooter` и `DefaultFooter`.

## Как выбрать

- Если футер статический — достаточно HTML-строки.
- Если в футере есть обработчики событий — создавайте DOM-узел через `Tag.render`.
- Если нужен стандартный контейнер с другим содержимым — наследуйте `DefaultFooter`.
- Если нужна полностью своя разметка — наследуйте `BaseFooter` и переопределите `render()`.

## Параметры

- `footer` — строка, `HTMLElement`, массив `HTMLElement` или класс футера.
- `footerOptions` — параметры, которые класс футера читает через `getOption()`.
- `TabOptions.footer` — футер отдельной вкладки.
- `TabOptions.showDefaultFooter` — показывает стандартный футер вкладки, по умолчанию `true`.

Выберите способ по задаче:

- HTML-строка — для статической разметки;
- DOM-узел — для разметки с обработчиками событий;
- массив DOM-узлов — для нескольких независимых элементов;
- `TabOptions.footer` — для футера отдельной вкладки;
- `DefaultFooter` — для стандартного контейнера с собственным содержимым;
- `BaseFooter` — для полностью своей разметки футера.

## Пример

Статическая разметка:

```js
const dialog = new Dialog({
    targetNode: button,
    footer: `
        <a href="/company/" class="ui-selector-footer-link ui-selector-footer-link-add">
            Открыть список сотрудников
        </a>
    `,
});
```

Обработчик события через `Tag.render`:

```js
import { Tag } from 'main.core';

const dialog = new Dialog({
    targetNode: button,
    footer: Tag.render`
        <span class="ui-selector-footer-link" onclick="${() => openInviteSlider()}">
            Пригласить сотрудника
        </span>
    `,
});
```

Класс на основе `DefaultFooter`:

```js
import { Tag } from 'main.core';
import { DefaultFooter } from 'ui.entity-selector';

class InviteFooter extends DefaultFooter
{
    getContent()
    {
        return this.cache.remember('content', () => {
            const label = this.getOption('label', 'Пригласить');

            return Tag.render`
                <span class="ui-selector-footer-link" onclick="${() => openInviteSlider()}">
                    ${label}
                </span>
            `;
        });
    }
}

const dialog = new Dialog({
    targetNode: button,
    footer: InviteFooter,
    footerOptions: {
        label: 'Пригласить сотрудника',
    },
});
```

Массив DOM-узлов для нескольких независимых элементов:

```js
import { Tag } from 'main.core';

const dialog = new Dialog({
    targetNode: button,
    footer: [
        Tag.render`
            <span class="ui-selector-footer-link" onclick="${() => openInviteSlider()}">
                Пригласить сотрудника
            </span>
        `,
        Tag.render`
            <span class="ui-selector-footer-conjunction">
                или
            </span>
        `,
        Tag.render`
            <span class="ui-selector-footer-link" onclick="${() => openGuestInviteSlider()}">
                пригласить гостя
            </span>
        `,
    ],
});
```

Класс на основе `BaseFooter` для полностью своей разметки:

```js
import { Tag } from 'main.core';
import { BaseFooter } from 'ui.entity-selector';

class CustomFooter extends BaseFooter
{
    render()
    {
        return this.cache.remember('content', () => {
            const label = this.getOption('label', 'Действие');

            return Tag.render`
                <div class="my-module-selector-footer">
                    <button type="button" onclick="${() => runFooterAction()}">
                        ${label}
                    </button>
                </div>
            `;
        });
    }
}

const dialog = new Dialog({
    targetNode: button,
    footer: CustomFooter,
    footerOptions: {
        label: 'Создать элемент',
    },
});
```

## Антипаттерны

### ❌ Пользовательские данные в HTML-строке футера
```js
// ПЛОХО: имя приходит от пользователя и вставляется как разметка
const dialog = new Dialog({
    targetNode: button,
    footer: `<span class="ui-selector-footer-link">${userName}</span>`,
});
```
**Почему плохо:** HTML-строка вставляется как разметка. Пользовательское значение может содержать теги и обработчики, что приводит к XSS.
**Как надо:** создавать DOM-узел через `Tag.render` и передавать текст как текстовое содержимое, а не как HTML.

### ❌ `showDefaultFooter: false` без своего футера вкладки

```js
tabs: [{ id: 'users', title: 'Сотрудники', showDefaultFooter: false }]
```
**Почему плохо:** вкладка остается без футера, и действие, на которое рассчитывал сценарий, исчезает.
**Как надо:** отключать стандартный футер только вместе с `TabOptions.footer`.

## Чек-лист

- [ ] Пользовательский текст не вставляется в HTML-строку футера?
- [ ] Обработчики событий навешаны на DOM-узел, а не на строку?
- [ ] `showDefaultFooter: false` сопровождается своим футером вкладки?
- [ ] Параметры класса читаются через `getOption()`, а не из свойств?

## Связанные разделы

- @docs/ui/entity-selector/dialog-tab-options.md — параметры футера вкладки.
- @docs/ui/entity-selector/dialog-stub-header-footer.md — `BaseFooter` и `DefaultFooter`.
- @docs/ui/entity-selector/options-header-footer.md — `FooterOptions`.
