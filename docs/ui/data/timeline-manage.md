---
title: "Записи, задания и подгрузка в ui.timeline"
description: "Управление записями ui.timeline: createItem, insertItem, deleteItem, pinItem, update, прикрепленные копии, updateTasks и подгрузка по onScrollToTheBottom."
ai_summary: "Лента хранит записи в трех списках: общий, прикрепленные и задания. createItem() создает запись, addItem() добавляет в конец, insertItem() вставляет в начало с анимацией, deleteItem() удаляет. update() принимает description, htmlDescription, data, userId. Прикрепленная запись — копия, обновлять нужно обе. updateTasks() приводит раздел заданий к новому набору."
tags: [bitrix, ui, timeline, javascript, tasks, scroll]
---

# Записи, задания и подгрузка в ui.timeline

## Описание

Лента хранит записи в трех списках: общий список, прикрепленные записи и запланированные задания. У каждого списка свои методы чтения, а методы изменения принимают уже созданный объект записи.

## Границы

- Покрывает: `createItem()`, `addItem()`, `renderItems()`, `insertItem()`, `deleteItem()`, `pinItem()`, `unPinItem()`, `update()`, `updateTasks()`, подгрузку по `onScrollToTheBottom`.
- Не покрывает: классы отрисовки записей, события ленты и их данные.
- Смежное — `@docs/ui/data/timeline.md`; типы записей — `@docs/ui/data/timeline-items.md`.

## Как выбрать

- Запись нужна в начале ленты — `insertItem()`; в конце — `addItem()` с последующим `renderItems()`.
- Состав прикрепленных восстанавливают из данных сервера — `pinItem()`; в `onPinClick` только сохраняют состояние.

## Параметры

| Метод | Описание |
| --- | --- |
| `createItem(data, itemClassName)` | Создает запись и возвращает ее; второй параметр отменяет выбор класса по коду типа. `null`, если объект не наследует `Item` |
| `addItem(item)` | Добавляет запись в конец общего списка; разметку не меняет — после него вызывают `renderItems()` |
| `renderItems()` | Дорисовывает записи общего списка, которых еще нет в разметке |
| `insertItem(item)` | Вставляет запись в начало с анимацией и добавляет разделитель дня. Запись с занятым идентификатором пропускает |
| `deleteItem(item)` | Удаляет запись с анимацией из того списка, где она находится |
| `pinItem(item)` / `unPinItem(item)` | Добавляет и убирает копию в разделе прикрепленных |
| `getItems()` / `getItem(id)` | Общий список и запись по идентификатору |
| `getPinnedItems()` / `getPinnedItem(id)` | Прикрепленные записи |
| `getTasks()` / `getTask(id)` | Запланированные задания |
| `updateTasks(tasks)` | Приводит раздел заданий к новому набору |

Прикрепленная запись — отдельная копия записи из общего списка с тем же идентификатором. `getItem()` и `getPinnedItem()` вернут два разных объекта, и после правки обновлять нужно оба. Метод `update(data)` принимает только `description`, `htmlDescription`, `data` и `userId`; заголовок и время он не меняет.

При нажатии на скрепку лента сама переключает раздел прикрепленных, меняет `isFixed` и только потом бросает `onPinClick`. Обработчику остается сохранить новое состояние на сервере.

`updateTasks(tasks)` сравнивает наборы по идентификаторам: отсутствующие записи удаляет с анимацией, новые добавляет, совпавшие обновляет через `update()`. Пустой набор убирает и заголовок раздела.

Подгрузка: событие `onScrollToTheBottom` только сообщает, что пользователь долистал до конца. Обработка включается, если записей не меньше `pageSize`; `enableLoadOnScroll()` и `disableLoadOnScroll()` управляют ею вручную.

## Пример

```js
const item = stream.getItem(commentId);
if (item)
{
    item.update(commentData);
}

const pinnedItem = stream.getPinnedItem(commentId);
if (pinnedItem)
{
    pinnedItem.update(commentData);
}
```

```js
stream.subscribe('onScrollToTheBottom', () => {
    stream.startProgress();

    loadNextPage().then((items) => {
        stream.stopProgress();

        if (items.length <= 0)
        {
            stream.disableLoadOnScroll();

            return;
        }

        items.forEach((data) => {
            const item = stream.createItem(data);
            if (item)
            {
                stream.addItem(item);
            }
        });

        stream.renderItems();
    });
});
```

## Антипаттерны

### ❌ Обновление только одной копии записи
```js
// ПЛОХО: прикрепленная копия останется старой
stream.getItem(commentId).update(data);
```
**Почему плохо:** прикрепленная запись — отдельный объект с тем же идентификатором; после правки расходятся общий список и раздел прикрепленных.
**Как надо:** обновлять обе копии: `getItem()` и `getPinnedItem()`.

### ❌ Ожидание автодогрузки без startProgress()
```js
// ПЛОХО: событие не повторится, пока идет загрузка
stream.subscribe('onScrollToTheBottom', () => loadNextPage());
```
**Почему плохо:** пока лента в состоянии загрузки, событие не повторяется; без `startProgress()` состояние не выставляется явно, а без `stopProgress()` индикатор остается.
**Как надо:** вызывать `startProgress()` в начале и `stopProgress()` после ответа.

### ❌ pinItem() в обработчике onPinClick
```js
// ПЛОХО: копия добавится дважды
stream.subscribe('onPinClick', () => stream.pinItem(item));
```
**Почему плохо:** лента уже применила изменение и добавила копию до события.
**Как надо:** в `onPinClick` только сохранять состояние; `pinItem()` и `unPinItem()` использовать при восстановлении состава из данных сервера.

## Чек-лист

- [ ] После `addItem()` вызывается `renderItems()`?
- [ ] При правке обновляются обе копии: `getItem()` и `getPinnedItem()`?
- [ ] Вокруг загрузки вызываются `startProgress()` и `stopProgress()`?
- [ ] `pinItem()` не вызывается внутри обработчика `onPinClick`?
- [ ] `update()` получает только `description`, `htmlDescription`, `data`, `userId`?

## Связанные разделы

- @docs/ui/data/timeline.md — создание ленты.
- @docs/ui/data/timeline-items.md — типы записей.
- @docs/ui/data/timeline-events.md — события.
