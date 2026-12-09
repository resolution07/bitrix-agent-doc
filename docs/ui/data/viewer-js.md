---
title: "JavaScript API просмотрщика ui.viewer"
description: "BX.UI.Viewer.Instance: openByNode, open, showNext, close, reloadCurrentItem, события Controller, SingleDocumentController и свой тип файла."
ai_summary: "BX.UI.Viewer.Instance управляет просмотром: openByNode, runActionByNode, setItems, open, showNext, showPrev, close, isOpen, getCurrentItem, reloadCurrentItem. События BX.UI.Viewer.Controller:onAfterShow и другие принимают через BX.addCustomEvent, а не EventEmitter. SingleDocumentController встраивает PDF, InlineController — остальные файлы."
tags: [bitrix, ui, viewer, javascript, events, pdf]
---

# JavaScript API просмотрщика ui.viewer

## Описание

Экземпляр просмотрщика доступен как `BX.UI.Viewer.Instance`. Он создается при первом обращении и существует до перезагрузки страницы. Внутри iframe свойство возвращает экземпляр верхнего окна, поэтому обращаться к нему из фрейма можно так же, как из основной страницы.

## Границы

- Покрывает: `BX.UI.Viewer.Instance` (`openByNode`, `open`, `showNext`, `close`, `getCurrentItem`, `reloadCurrentItem`), `buildItemByNode()`, `bind()`, события `Controller`, `SingleDocumentController`, `InlineController`.
- Не покрывает: разметку `ItemAttributes`, группы файлов и действия.
- Смежное — `@docs/ui/data/viewer.md`; группы — `@docs/ui/data/viewer-groups-actions.md`.

## Как выбрать

- Один PDF в блоке страницы — `SingleDocumentController`; остальные файлы — `InlineController`; обычное окно — `openByNode()`.

## Параметры

| Метод | Описание |
| --- | --- |
| `openByNode(node)` | Открывает просмотр по размеченному элементу; группу и список собирает так же, как обработчик клика |
| `runActionByNode(node, actionId, params)` | Запускает действие для файла, не открывая окно |
| `setItems(items)` | Заменяет список файлов; возвращает промис, выполняемый после загрузки расширений |
| `open(index)` | Открывает окно и показывает файл с указанным номером |
| `showNext()` / `showPrev()` | Переходят к следующему и предыдущему файлу |
| `close()` | Закрывает окно |
| `isOpen()` | `true`, если окно открыто; до первого открытия `undefined` |
| `getCurrentItem()` | Объект показанного файла |
| `reloadCurrentItem(options)` | Пересобирает файл по элементу разметки; для видео ключ `forceTransformation` запускает конвертацию заново |

Отдельный объект файла строит `BX.UI.Viewer.buildItemByNode(node)`. Для динамически добавленных элементов используют делегированный обработчик `BX.UI.Viewer.bind(container, filter)`.

События просмотрщика: `BX.UI.Viewer.Controller:onSetItems`, `onBeforeShow`, `onAfterShow`, `onItemError`, `onClose`, `onFindType`. Расширение шлет их механизмом `BX.onCustomEvent`, поэтому подписываются через `BX.addCustomEvent`; обработчик получает параметры по отдельности, а не одним объектом события.

Встроенный показ: `BX.UI.Viewer.SingleDocumentController` выводит один PDF в блоке страницы с параметрами `baseContainer`, `stretch` и методами `setPdfSource()`, `setScale()`, `print()`. Для остальных типов служит `BX.UI.Viewer.InlineController`.

Свой тип: серверный класс-наследник `\Bitrix\Main\UI\Viewer\Renderer\Renderer` (`getAllowedContentTypes()`, `getJsType()`, `getSizeRestriction()`, `render()`, `getData()`) регистрируют на событии `onPreviewRendererBuildList` модуля `main`, возвращая `EventResult` с типом `SUCCESS`. Клиентский класс наследуют от `BX.UI.Viewer.Item` и связывают функцией `BX.UI.Viewer.addType(type, className)` или атрибутом `data-viewer-type-class`.

## Пример

```js
document.getElementById('openDocument').addEventListener('click', function() {
    BX.UI.Viewer.Instance.openByNode(document.getElementById('documentLink'));
});
```

```js
BX.Catalog.Viewer.Actions.edit = function(item, params) {
    BX.ajax.runAction('catalog.document.update', {
        data: { documentId: params.documentId },
    }).then(function() {
        if (BX.UI.Viewer.Instance.isOpen())
        {
            BX.UI.Viewer.Instance.reloadCurrentItem();
        }
    });
};
```

```js
BX.addCustomEvent('BX.UI.Viewer.Controller:onAfterShow', function(controller, item) {
    console.log(item.getTitle());
});
```

```js
const container = document.getElementById('documentContainer');
const link = document.getElementById('documentLink');

const viewer = new BX.UI.Viewer.SingleDocumentController({
    baseContainer: container,
    stretch: true,
});

viewer.setItems([BX.UI.Viewer.buildItemByNode(link)]);
viewer.setScale(1.2);
viewer.open();
```

## Антипаттерны

### ❌ Подписка на события через EventEmitter
```js
// ПЛОХО: обработчик не сработает
EventEmitter.subscribe('BX.UI.Viewer.Controller:onAfterShow', handler);
```
**Почему плохо:** просмотрщик шлет события через `BX.onCustomEvent`, и подписка через `EventEmitter` их не поймает.
**Как надо:** использовать `BX.addCustomEvent` с функцией-обработчиком, принимающей параметры по отдельности.

### ❌ Ожидание обновления окна после действия edit
```js
// ПЛОХО: содержимое окна останется прежним
BX.ajax.runAction('catalog.document.update', { data });
```
**Почему плохо:** встроенное действие `edit` не обновляет содержимое окна; после сохранения файл нужно перерисовать.
**Как надо:** вызывать `BX.UI.Viewer.Instance.reloadCurrentItem()` после ответа сервера.

### ❌ Обработчик клика только на существующие элементы
```js
// ПЛОХО: новые элементы списка не откроются
document.querySelectorAll('[data-viewer]').forEach(bindClick);
```
**Почему плохо:** элементы, дорисованные позже, не получат обработчик.
**Как надо:** использовать делегирование: `BX.UI.Viewer.bind(container, filter)`.

## Чек-лист

- [ ] События просмотрщика ловятся через `BX.addCustomEvent`, а не `EventEmitter`?
- [ ] После действия `edit` вызывается `reloadCurrentItem()`?
- [ ] Для динамических элементов используется `BX.UI.Viewer.bind()`?
- [ ] Свой тип зарегистрирован через `onPreviewRendererBuildList` и `addType()`?
- [ ] `isOpen()` проверяется перед обращением к открытому окну?

## Связанные разделы

- @docs/ui/data/viewer.md — разметка ссылки.
- @docs/ui/data/viewer-groups-actions.md — группы и действия.
- @docs/ui/data/viewer-endpoint.md — точка отдачи файла.
