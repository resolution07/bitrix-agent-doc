---
title: "Файл, флажки и составное поле ui.forms"
description: "Выбор файла в ui.forms: ui-ctl-file-link, file-btn, file-drop, флажки ui-ctl-checkbox и radio, плитки selector и составное поле ui-ctl__combined-input."
ai_summary: "Поле файла собирают на label: input скрыт, видимую часть рисует ui-ctl-label-text, варианты — ui-ctl-file-link, file-btn и file-drop. Флажки и переключатели делают через ui-ctl-checkbox и ui-ctl-radio, плитки — через selector-классы. Составное поле ui-ctl__combined-input несет рамку само, а ui-ctl-icon стоит в потоке."
tags: [bitrix, ui, forms, file, checkbox, css]
---

# Файл, флажки и составное поле ui.forms

## Описание

Отдельные типы полей требуют своей структуры: выбор файла и флажки собирают на теге `label`, а составное поле меняет владельца рамки. Во всех случаях элемент ввода остается обычным HTML-тегом, а расширение задает только оформление.

## Границы

- Покрывает: поле файла на `label` (`ui-ctl-file-link`, `ui-ctl-file-btn`, `ui-ctl-file-drop`), флажки и переключатели, плитки selector, составное поле `ui-ctl__combined-input`.
- Не покрывает: списки, `textarea` и поля даты, показ ошибки и успешной проверки.
- Смежное — `@docs/ui/forms/forms-select-textarea.md`, `@docs/ui/forms/forms-errors.md`.

## Как выбрать

- Если форма должна работать с клавиатуры — `ui-ctl-checkbox` или `ui-ctl-radio`; если нужна плитка — `ui-ctl-checkbox-selector`.
- Если файл выбирают кнопкой — `ui-ctl-file-btn`; если ссылкой — `ui-ctl-file-link`; если перетаскиванием — `ui-ctl-file-drop`.

## Параметры

Выбор файла: поля собирают на теге `label`, элемент ввода скрывается, видимую часть рисует подпись `ui-ctl-label-text`. Клик по подписи открывает системный диалог выбора файла, потому что подпись и поле находятся в одном `label`.

- `ui-ctl-file-link` — подпись выглядит как ссылка с пунктирным подчеркиванием;
- `ui-ctl-file-btn` — подпись выглядит как кнопка, скругление задает `--ui-field-border-radius`;
- `ui-ctl-file-drop` — область перетаскивания 640 на 300 пикселей с пунктирной рамкой; внутри можно вывести `span` с основной надписью и `small` с пояснением.

Флажок и переключатель: классы `ui-ctl-checkbox` и `ui-ctl-radio` выстраивают элемент ввода и подпись в строку и оставляют стандартный вид. Классы `ui-ctl-checkbox-selector` и `ui-ctl-radio-selector` задают вариант плитки: стандартный ввод скрывается, плитку рисует `ui-ctl-inner`, отметка появляется в правом верхнем углу. Внутри плитки `ui-ctl-label-img` задает картинку (22 px у флажка, 21 на 20 px у переключателя), `ui-ctl-label-text` — подпись. Выбор показывается состоянием `checked` или классом `selected` на `label`.

Составное поле: `ui-ctl__combined-input` собирает поле с кнопками. Обертка выстраивает содержимое в строку и забирает рамку себе, а элемент ввода теряет рамку и скругление. Цветовые классы и `ui-ctl-warning`/`ui-ctl-success` ставят на саму обертку `ui-ctl`. Порядок частей задают `ui-ctl-before` и `ui-ctl-after`; служебные элементы — `ui-ctl-icon` (одна иконка 26 px в потоке) и `ui-ctl-icon__set` (группа кнопок с вертикальной линией).

## Пример

```html
<label class="ui-ctl ui-ctl-file-btn">
    <input type="file" class="ui-ctl-element" name="document">
    <div class="ui-ctl-label-text">Выбрать файл</div>
</label>
```

```html
<label class="ui-ctl ui-ctl-checkbox">
    <input type="checkbox" class="ui-ctl-element" name="notify" value="Y">
    <span class="ui-ctl-label-text">Уведомить ответственного</span>
</label>
```

```html
<div class="ui-ctl ui-ctl__combined-input ui-ctl-w100">
    <div class="ui-ctl-icon__set ui-ctl-after">
        <button type="button" class="ui-btn ui-btn-link">Показать</button>
        <button type="button" class="ui-btn ui-btn-link">Копировать</button>
    </div>
    <input type="password" class="ui-ctl-element" value="secret">
</div>
```

## Антипаттерны

### ❌ Плитка selector для клавиатурной формы
```html
<!-- ПЛОХО: input скрыт через display: none -->
<label class="ui-ctl ui-ctl-radio-selector">
    <input type="radio" class="ui-ctl-element" name="color" value="red">
</label>
```
**Почему плохо:** плитка скрывает стандартный элемент ввода правилом `display: none`, поэтому он выпадает из порядка обхода по Tab.
**Как надо:** для формы, которая должна работать с клавиатуры, использовать `ui-ctl-checkbox` и `ui-ctl-radio`: они оставляют стандартный элемент видимым.

### ❌ Ожидание приема файлов от ui-ctl-file-drop
```html
<!-- ПЛОХО: область выглядит как dropzone, но файлы не принимает -->
<label class="ui-ctl ui-ctl-file-drop"></label>
```
**Почему плохо:** область получает только оформление; прием перетащенных файлов и события `dragover` и `drop` обрабатывает код формы.
**Как надо:** реализовать прием файлов самостоятельно или использовать готовый механизм загрузки.

### ❌ Цвет ошибки на обертке составного поля
```html
<!-- ПЛОХО: рамка элемента ввода уже не используется -->
<div class="ui-ctl-container ui-ctl-warning">
    <div class="ui-ctl ui-ctl__combined-input">...</div>
</div>
```
**Почему плохо:** в составном поле рамку несет обертка `ui-ctl`, а не элемент ввода; цветовой класс на контейнере покрасит рамку, которой здесь нет.
**Как надо:** ставить `ui-ctl-warning` на саму обертку `ui-ctl`; если нужна красная подсказка `ui-ctl-bottom`, оставить класс и на контейнере.

## Чек-лист

- [ ] Элемент ввода скрыт, а подпись лежит в том же `label`?
- [ ] Для клавиатурной формы выбраны `ui-ctl-checkbox` или `ui-ctl-radio`, а не плитка?
- [ ] Прием перетащенных файлов реализован в коде, а не ожидается от `ui-ctl-file-drop`?
- [ ] В составном поле `ui-ctl-warning` стоит на обертке `ui-ctl`?
- [ ] Выбор плитки показан состоянием `checked` или классом `selected`?

## Связанные разделы

- @docs/ui/forms/forms-select-textarea.md — списки, textarea и дата.
- @docs/ui/forms/forms-errors.md — ошибка и успешная проверка.
- @docs/ui/data/uploader.md — прием файлов от браузера.
