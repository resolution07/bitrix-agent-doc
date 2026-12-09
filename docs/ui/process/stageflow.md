---
title: "Поток стадий ui.stageflow"
description: "Расширение ui.stageflow: класс Chart, контейнер с position relative, параметры backgroundColor, currentStage, isActive, onStageChange и описание стадий."
ai_summary: "Chart рисует горизонтальную полосу стадий. Конструктор принимает параметры backgroundColor, currentStage, isActive, onStageChange, labels и массив стадий с полями id, name, color, isSuccess, isFail, isDisable. Цвет задают HEX без решетки. Полоса растягивается по позиционированному предку, поэтому контейнеру нужны position: relative и высота."
tags: [bitrix, ui, stageflow, javascript, chart]
---

# Поток стадий ui.stageflow

## Описание

Поток стадий — горизонтальная полоса, которая показывает жизненный цикл объекта. Пройденные стадии залиты цветом текущей стадии, оставшиеся — цветом фона. Пользователь переводит объект на другую стадию нажатием на нее.

Поток размещают на странице отдельного объекта — заявки, документа, задания, — когда пользователю нужно видеть, где объект находится сейчас, и менять это одним нажатием. Набор стадий задают в коде при создании потока.

Расширение только отрисовывает данные и сообщает о выборе пользователя. Текущую стадию оно не переставляет и запросы к серверу не отправляет.

```php
\Bitrix\Main\UI\Extension::load('ui.stageflow');
```

```js
import { StageFlow } from 'ui.stageflow';
```

Классы лежат внутри объекта: `StageFlow.Chart` и `StageFlow.Stage`. Вне модульного JavaScript объект доступен как `BX.UI.StageFlow`.

## Границы

- Покрывает: расширение `ui.stageflow`, класс `StageFlow.Chart`, параметры `backgroundColor`, `currentStage`, `isActive`, `onStageChange`, `labels` и поля стадии.
- Не покрывает: смену стадии и запрет переходов, финальную стадию.
- Смежное — `@docs/ui/process/stageflow-final.md`; `@docs/ui/process/stageflow-change.md`.

## Как выбрать

- Нужно только показать состояние — создайте поток с `isActive: false`.
- Пользователь должен менять стадию — включите `isActive` и задайте `onStageChange`.
- Нужна финальная стадия с выбором результата — отметьте стадии `isSuccess` и `isFail`.

## Параметры

| Параметр `Chart` | Тип | Описание |
| --- | --- | --- |
| `backgroundColor` | `string` | Цвет непройденных стадий, строка ровно из шести символов |
| `currentStage` | `number` \| `string` | Идентификатор текущей стадии; заливаются она и предыдущие. По умолчанию `0` |
| `isActive` | `boolean` | Разрешает менять стадию. По умолчанию `false` |
| `onStageChange` | `Function` | Обработчик смены стадии, получает объект `Stage` |
| `labels` | `Object` | Подписи стадии завершения и окон выбора результата |

| Поле стадии | Тип | Описание |
| --- | --- | --- |
| `id` | `number` \| `string` | Идентификатор, целое число больше нуля |
| `name` | `string` | Название стадии |
| `color` | `string` | Цвет заливки шестизначным HEX без решетки |
| `isSuccess` | `boolean` | Успешное завершение; в полосе не рисуется |
| `isFail` | `boolean` | Провальное завершение; в полосе не рисуется |
| `isDisable` | `boolean` | Заблокированная стадия: полупрозрачная, но нажатие проходит |

Поля `id`, `name` и `color` обязательны. Поток рисует стадии в порядке массива и сам их не сортирует. Успешная стадия должна быть хотя бы одна.

## Пример

```html
<div class="document-stageflow" id="document-stageflow"></div>
```

```css
.document-stageflow
{
    position: relative;
    height: 32px;
}
```

```js
import { StageFlow } from 'ui.stageflow';

const stages = [
    { id: 1, name: 'Черновик', color: 'a8adb4' },
    { id: 2, name: 'На проверке', color: '47d1e2' },
    { id: 3, name: 'Утвержден', color: '7bd500', isSuccess: true },
    { id: 4, name: 'Отклонен', color: 'ff5752', isFail: true },
    { id: 5, name: 'Отозван', color: 'cb3e3e', isFail: true },
];

const chart = new StageFlow.Chart({
    backgroundColor: 'd3d7dc',
    currentStage: 2,
    isActive: true,
    onStageChange: (stage) => {
        console.log(stage.getName());
    },
}, stages);

document.getElementById('document-stageflow').appendChild(chart.render());
```

## Антипаттерны

### ❌ Контейнер без position: relative и высоты
```css
/* ПЛОХО: поток не виден или растянут на всю страницу */
.document-stageflow { width: 100%; }
```
**Почему плохо:** полосу расширение растягивает по всем четырем сторонам ближайшего позиционированного предка; без `position: relative` и высоты поток отрисуется неправильно.
**Как надо:** задавать контейнеру `position: relative` и фиксированную высоту.

### ❌ Цвет с решеткой в backgroundColor
```js
// ПЛОХО: создание потока прервется ошибкой
new StageFlow.Chart({ backgroundColor: '#d3d7dc' }, stages);
```
**Почему плохо:** параметр принимает только строку ровно из шести символов; значение с решеткой расширение отбрасывает, и создание потока прерывается ошибкой.
**Как надо:** передавать HEX без решетки: `d3d7dc`. В поле `color` решетка ошибки не даст, но стадия получит неверный цвет.

### ❌ Поток без currentStage
```js
// ПЛОХО: все стадии цветом фона, заливки нет
new StageFlow.Chart({ backgroundColor: 'd3d7dc' }, stages);
```
**Почему плохо:** без `currentStage` поток не показывает, где находится объект.
**Как надо:** передавать идентификатор текущей стадии всегда, даже если объект на первой стадии.

## Чек-лист

- [ ] Контейнеру заданы `position: relative` и высота?
- [ ] `backgroundColor` передан HEX без решетки?
- [ ] `currentStage` задан всегда?
- [ ] У каждой стадии есть `id`, `name` и `color`?
- [ ] Хотя бы одна стадия помечена `isSuccess: true`?

## Связанные разделы

- @docs/ui/process/stageflow-final.md — финальная стадия и выбор результата.
- @docs/ui/process/stageflow-change.md — смена стадии и запрет переходов.
- @docs/ui/data/timeline.md — история смены стадий.
