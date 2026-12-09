---
title: "Блок формы по флажку: LayoutForm"
description: "Класс LayoutForm из ui.layout-form: разметка data-form-row-hidden и ui-form-row-hidden, создание объекта с container, событие onToggle и ограничения."
ai_summary: "LayoutForm раскрывает блок ui-form-row-hidden по клику на управляющий элемент data-form-row-hidden с флажком. Блок должен идти сразу за управляющим элементом. Объект создают с container и ищет элементы один раз. Флажок меняется из кода, событие change не срабатывает — состояние читают из onToggle."
tags: [bitrix, ui, layout-form, javascript, form, events]
---

# Блок формы по флажку: LayoutForm

## Описание

Часть формы можно скрыть под флажком: пользователь отмечает флажок, и блок раскрывается. За это отвечает класс `LayoutForm` из `ui.layout-form`. Разметка состоит из двух соседних элементов: управляющего элемента с атрибутом `data-form-row-hidden` (внутри — флажок с классом `ui-ctl-element` и типом `checkbox`) и скрываемого блока с классом `ui-form-row-hidden`.

Блок должен идти сразу за управляющим элементом: расширение берет следующий соседний элемент. Если блок вложен в управляющий элемент или между ними стоит другой элемент, раскрытие не сработает.

Обработчик клика расширение вешает на весь управляющий элемент, поэтому блок переключает клик по любой его части. Начальное состояние берется из разметки: если у флажка стоит `checked`, блок открыт сразу. Управляющие элементы можно вкладывать друг в друга.

При раскрытии расширение само добавляет блоку класс `ui-form-row-hidden-show` — в разметке его писать не нужно. Вместе с классом блок получает отступы 15 пикселей сверху и снизу, переход занимает 0,15 секунды.

## Границы

- Покрывает: класс `LayoutForm` из `ui.layout-form`, разметку `data-form-row-hidden` и `ui-form-row-hidden`, параметр `container`, событие `onToggle`.
- Не покрывает: каркас формы и строки, сборку полей `ui.forms`.
- Смежное — `@docs/ui/forms/layout-form.md`, `@docs/ui/forms/layout-form-rows.md`.

## Как выбрать

- Если нужен один объект на форму — передайте `container` с корнем; если разметка появилась позже — создайте отдельный объект.
- Если подписка нужна в объекте — `subscribe('onToggle')`; если глобально — `EventEmitter.subscribe('BX.UI.LayoutForm:onToggle')`.

## Параметры

```html
<div class="ui-form" id="document-settings">
    <div class="ui-form-row">
        <div class="ui-form-label" data-form-row-hidden>
            <label class="ui-ctl ui-ctl-checkbox">
                <input type="checkbox" class="ui-ctl-element">
                <span class="ui-ctl-label-text">Дополнительные параметры</span>
            </label>
        </div>
        <div class="ui-form-row-hidden">
            <div class="ui-form-row">
                <div class="ui-form-label">Единица измерения</div>
                <div class="ui-form-content">
                    <div class="ui-ctl ui-ctl-w100">
                        <input type="text" class="ui-ctl-element" placeholder="шт">
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
```

```js
import { LayoutForm } from 'ui.layout-form';

const layoutForm = new LayoutForm({
    container: document.getElementById('document-settings'),
});
```

```ts
type LayoutOptions = {
    container?: HTMLElement;
};
```

| Параметр | Тип | Описание |
| --- | --- | --- |
| `container` | `HTMLElement` | Узел, внутри которого расширение ищет управляющие элементы. По умолчанию `document.documentElement` |

Объект ищет управляющие элементы один раз при создании. Разметку, которая появилась позже, объект не обработает — создайте для нее отдельный объект с ее контейнером.

## Пример

```js
layoutForm.subscribe('onToggle', (event) => {
    const { checkbox } = event.getData();

    // Пока блок свернут, поля из него не отправляем
    setDocumentSettingsEnabled(checkbox.checked);
});
```

```js
import { EventEmitter } from 'main.core.events';

EventEmitter.subscribe('BX.UI.LayoutForm:onToggle', (event) => {
    const { checkbox } = event.getData();

    setDocumentSettingsEnabled(checkbox.checked);
});
```

Событие `onToggle` срабатывает при каждом клике по управляющему элементу — и при раскрытии, и при сворачивании. Данные события содержат поле `checkbox` — узел флажка. Метод `unsubscribe('onToggle', handler)` отписывает обработчик.

## Антипаттерны

### ❌ Обработчик change на флажке
```js
// ПЛОХО: change не сработает
checkbox.addEventListener('change', handleChange);
```
**Почему плохо:** расширение выключает у флажка прием кликов и переставляет его само, отменяя стандартное действие `label`; флажок меняется из кода, поэтому `change` у него не срабатывает.
**Как надо:** узнавать новое состояние из события `onToggle`.

### ❌ Блок не сразу за управляющим элементом
```html
<!-- ПЛОХО: между элементами стоит подсказка -->
<div class="ui-form-label" data-form-row-hidden>...</div>
<div class="ui-ctl-bottom">Подсказка</div>
<div class="ui-form-row-hidden">...</div>
```
**Почему плохо:** расширение берет следующий соседний элемент; любой элемент между управляющим и скрываемым блоком ломает раскрытие.
**Как надо:** размещать `ui-form-row-hidden` непосредственно после управляющего элемента.

### ❌ Управляющий элемент без флажка
```html
<!-- ПЛОХО: инициализация прервется ошибкой -->
<div class="ui-form-label" data-form-row-hidden>Дополнительно</div>
<div class="ui-form-row-hidden">...</div>
```
**Почему плохо:** расширение обращается к найденному флажку без проверки; элемент без флажка прерывает инициализацию с ошибкой, и остальные блоки контейнера перестают работать.
**Как надо:** всегда вкладывать в управляющий элемент флажок `ui-ctl-element` с типом `checkbox`.

### ❌ Второй LayoutForm для того же контейнера
```js
// ПЛОХО: один клик переключит блок дважды
new LayoutForm({ container: form });
new LayoutForm({ container: form });
```
**Почему плохо:** снять обработчики после создания нельзя, второй объект навесит второй обработчик, и блок будет переключаться дважды.
**Как надо:** создавать один объект на контейнер.

## Чек-лист

- [ ] Блок `ui-form-row-hidden` идет сразу за управляющим элементом?
- [ ] В управляющем элементе есть флажок с классом `ui-ctl-element`?
- [ ] Для контейнера создан один объект `LayoutForm`?
- [ ] Состояние читается из события `onToggle`, а не из `change`?
- [ ] Класс `ui-form-row-hidden-show` не написан в разметке вручную?

## Связанные разделы

- @docs/ui/forms/layout-form.md — каркас формы.
- @docs/ui/forms/layout-form-rows.md — строки, секции и группы.
- @docs/ui/forms/forms-layout.md — поля `ui.forms`.
