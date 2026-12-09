---
title: "Смена стадии и запрет переходов в ui.stageflow"
description: "onStageChange и setCurrentStageId в ui.stageflow: методы Stage, чтение стадий, изменение названия и цвета, блокировка через наследника Chart."
ai_summary: "onStageChange получает Stage с методами getId, getName, isSuccess, isFail. Поток сам не переставляет стадию: после ответа сервера вызывают setCurrentStageId(). Методы чтения: getStages, getStageById, getSuccessStage, getFailStages, getFinalStage. isDisable только выглядит блокировкой, проверку делают в наследнике Chart."
tags: [bitrix, ui, stageflow, javascript, events, inheritance]
---

# Смена стадии и запрет переходов в ui.stageflow

## Описание

Своих событий расширение не бросает. Единственная точка связи — функция из параметра `onStageChange`. Поток вызывает ее и передает объект `Stage` — стадию, которую выбрал пользователь.

Обработчик не вызывается, если поток создан с `isActive: false` или пользователь нажал на текущую стадию. Текущую стадию поток сам не переставляет: отправьте изменение на сервер, а после успешного ответа вызовите `setCurrentStageId()` — он меняет стадию и сразу перекрашивает полосу, повторный `render()` не нужен.

## Границы

- Покрывает: `onStageChange`, объект `Stage` (`getId`, `getName`, `isSuccess`, `isFail`), методы чтения `Chart`, `setCurrentStageId()`, `addBackLightUpToStage()` и `isDisable`.
- Не покрывает: создание потока и описание стадий, финальную стадию.
- Смежное — `@docs/ui/process/stageflow.md`; `@docs/ui/process/stageflow-final.md`.

## Как выбрать

- Нужно изменить стадию после сохранения на сервере — вызывайте `setCurrentStageId()` в `then()`.
- Нужно запретить переход — наследуйте `Chart` и проверяйте `isDisabled()` в `onStageClick()`.

## Параметры

Методы стадии: `getId()`, `getName()`, `isSuccess()`, `isFail()`, `setName(name)` (сразу обновляет текст), `setColor(color)` (меняет цвет в данных, но не перекрашивает полосу), `setDisable(isDisable)`, `isDisabled()`, `isFinal()`.

Методы чтения `Chart`: `getStages()` (объект `Map`, у стадии завершения ключ `final`), `getStageById(id)` (`undefined`, если стадии нет), `getSuccessStage()` (последняя успешная или `null`), `getFailStages()` (массив), `getFirstFailStage()`, `getFinalStage()`. Метод `isFinal()` возвращает `true` и для успешной, и для провальной стадии.

Перекрашивает полосу `addBackLightUpToStage()`: заливает все стадии до указанной включительно, а без аргументов берет текущую. Заменить набор стадий у созданного потока нельзя — только создать новый объект.

Признак `isDisable` выглядит как блокировка: стадия полупрозрачная, курсор показывает запрет, но нажатие проходит и вызывает `onStageChange`. Проверку делают в наследнике `Chart`, переопределяя `onStageClick(stage)`, `onFinalStageClick(stage)`, `onStageMouseHover(stage)` и `onStageMouseLeave(stage)`; после своей проверки вызывают реализацию родителя через `super`.

## Пример

```js
import { StageFlow } from 'ui.stageflow';

let isSaving = false;

const chart = new StageFlow.Chart({
    backgroundColor: 'd3d7dc',
    currentStage: 2,
    isActive: true,
    onStageChange: (stage) => {
        if (isSaving)
        {
            return;
        }
        isSaving = true;

        BX.ajax.runAction('example.Document.setStage', {
            data: {
                id: 1,
                stageId: stage.getId(),
            },
        }).then((response) => {
            isSaving = false;
            chart.setCurrentStageId(response.data.stageId);
        }).catch(() => {
            isSaving = false;
        });
    },
}, stages);
```

```js
class DocumentChart extends StageFlow.Chart
{
    onStageClick(stage)
    {
        if (stage.isDisabled())
        {
            return;
        }

        super.onStageClick(stage);
    }
}
```

```js
const stage = chart.getStageById(2);

stage.setName('На согласовании');
stage.setColor('ffa900');

chart.addBackLightUpToStage();
```

## Антипаттерны

### ❌ Перестановка стадии до ответа сервера
```js
// ПЛОХО: полоса покажет стадию, которую сервер не сохранил
chart.setCurrentStageId(stage.getId());
BX.ajax.runAction('example.Document.setStage', { data: { stageId: stage.getId() } });
```
**Почему плохо:** при ошибке запроса полоса останется на новой стадии, хотя объект на сервере не изменился.
**Как надо:** вызывать `setCurrentStageId()` в `then()` после успешного ответа.

### ❌ Расчет на запрет isDisable
```js
// ПЛОХО: нажатие все равно вызовет обработчик
stages: [{ id: 2, name: 'На проверке', color: '47d1e2', isDisable: true }]
```
**Почему плохо:** `isDisable` меняет только вид стадии; нажатие по ней проходит и вызывает `onStageChange`.
**Как надо:** наследовать `Chart` и проверять `stage.isDisabled()` в `onStageClick()`.

### ❌ Построение цепочки на результате setCurrentStageId()
```js
// ПЛОХО: при неизвестном id вернется undefined
chart.setCurrentStageId(99).render();
```
**Почему плохо:** при отсутствии стадии с таким идентификатором метод ничего не меняет и возвращает `undefined`.
**Как надо:** не строить цепочку вызовов на его результате и проверять идентификатор.

## Чек-лист

- [ ] `setCurrentStageId()` вызывается после успешного ответа сервера?
- [ ] Запрет перехода реализован в наследнике `Chart`?
- [ ] В `onStageClick()` вызывается `super` после своей проверки?
- [ ] Цепочка вызовов не строится на результате `setCurrentStageId()`?
- [ ] Перекраска выполняется через `addBackLightUpToStage()` без повторного `render()`?

## Связанные разделы

- @docs/ui/process/stageflow.md — создание потока и стадии.
- @docs/ui/process/stageflow-final.md — финальная стадия.
- @docs/ui/data/timeline.md — лента событий смены стадий.
