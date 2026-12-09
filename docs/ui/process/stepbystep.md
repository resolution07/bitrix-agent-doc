---
title: "Список шагов ui.stepbystep"
description: "Расширение ui.stepbystep: класс StepByStep, подключение, контейнер и параметр content, метод init и вставка списка на страницу."
ai_summary: "StepByStep рисует вертикальную цепочку пронумерованных блоков. Конструктор принимает target (HTMLElement) и content (массив групп), init() собирает разметку и вставляет ее в target. Если target или content не заданы, init() ничего не делает. init() очищает контейнер перед вставкой."
tags: [bitrix, ui, stepbystep, javascript, steps]
---

# Список шагов ui.stepbystep

## Описание

Список шагов — вертикальная цепочка пронумерованных блоков, соединенных линией. В блоке есть номер шага, заголовок и произвольное содержимое.

Список размещают там, где пользователь идет сверху вниз: подключает внешний сервис, собирает код для вставки, настраивает инструмент в первый раз. Все шаги видны сразу, переключения между ними нет.

Расширение только отрисовывает переданные блоки. Содержимое шага готовит разработчик, и в его работу расширение не вмешивается: не хранит состояние шагов, не помечает их выполненными и не отправляет события.

В Bitrix Framework за список шагов отвечает расширение `ui.stepbystep`. Оно экспортирует один класс `StepByStep`.

## Границы

- Покрывает: расширение `ui.stepbystep`, класс `StepByStep`, параметры `target` и `content`, метод `init()` и вставку списка на страницу.
- Не покрывает: описание шагов, заголовки и подсказки.
- Смежное — `@docs/ui/process/stepbystep-steps.md`; `@docs/ui/controls/hint-markup.md`.

## Как выбрать

- Контейнер уже есть в разметке — передайте `target` и вызовите `init()`.
- Контейнер появится позже — задайте `target` после создания объекта.

## Параметры

```php
\Bitrix\Main\UI\Extension::load('ui.stepbystep');
```

```js
import { StepByStep } from 'ui.stepbystep';
```

После загрузки расширения класс доступен глобально как `BX.UI.StepByStep`. Серверной части у расширения нет.

- `target` — контейнер, в который `init()` вставляет собранный список. Тип `HTMLElement`. По умолчанию `null`.
- `content` — массив с описанием шагов. По умолчанию `null`.

Метод `init()` собирает разметку и вставляет ее в контейнер. Если `target` или `content` не заданы, метод молча ничего не делает.

## Пример

```html
<div id="widget-setup-steps"></div>
```

```js
import { StepByStep } from 'ui.stepbystep';
import { Tag } from 'main.core';

const formatStep = Tag.render`
    <div>
        <label><input type="radio" name="format" value="inline" checked> Встроенный блок</label>
        <label><input type="radio" name="format" value="button"> Кнопка</label>
    </div>
`;

const designStep = Tag.render`
    <div>
        <label>Цвет фона <input type="color" name="background" value="#f8f9fa"></label>
    </div>
`;

const codeStep = Tag.render`<textarea readonly rows="3"></textarea>`;

const steps = new StepByStep({
    target: document.getElementById('widget-setup-steps'),
    content: [
        { html: [{ header: 'Выберите формат вывода', node: formatStep }] },
        { html: [{ header: 'Настройте оформление', node: designStep }] },
        { html: [{ header: 'Скопируйте код для вставки', node: codeStep }] },
    ],
});

steps.init();
```

## Антипаттерны

### ❌ Общий контейнер страницы вместо отдельного узла
```js
// ПЛОХО: все содержимое блока будет удалено
new StepByStep({ target: document.getElementById('page-content'), content });
```
**Почему плохо:** перед вставкой `init()` удаляет из контейнера все, что в нем было, поэтому готовые блоки страницы пропадут.
**Как надо:** отводить списку отдельный пустой узел.

### ❌ Изменение content после init()
```js
// ПЛОХО: список останется прежним
steps.init();
steps.content = newSteps;
```
**Почему плохо:** разметку расширение собирает один раз и запоминает; изменение массива `content` после первого `init()` не обновит список.
**Как надо:** создавать новый экземпляр `StepByStep` для другого набора шагов.

### ❌ init() без target в расчете на ошибку
```js
// ПЛОХО: ничего не произойдет и сообщения не будет
new StepByStep({ content }).init();
```
**Почему плохо:** при незаданном `target` или `content` метод молча ничего не делает, и проблему трудно заметить.
**Как надо:** проверять контейнер и массив шагов до вызова `init()`.

## Чек-лист

- [ ] Для списка отведен отдельный пустой узел, а не контейнер страницы?
- [ ] `init()` вызывается после того, как заданы `target` и `content`?
- [ ] Для другого набора шагов создается новый экземпляр `StepByStep`?
- [ ] `content` не меняется после `init()`?
- [ ] Расширение загружено через `Extension::load('ui.stepbystep')`?

## Связанные разделы

- @docs/ui/process/stepbystep-steps.md — описание шагов, заголовки и вставка в свою разметку.
- @docs/ui/process/stageflow.md — поток стадий для переключения состояния.
- @docs/ui/controls/hint-markup.md — подсказка у заголовка шага.
