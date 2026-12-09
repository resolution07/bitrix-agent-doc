---
title: "Группы файлов и действия ui.viewer"
description: "Группы файлов в ui.viewer: setGroupBy, листание стрелками, cycleMode, миниатюры, data-unified-link и меню действий addAction."
ai_summary: "setGroupBy() объединяет файлы одной записи: просмотрщик собирает элементы с тем же data-viewer-group-by и показывает стрелки и миниатюры. setOptionsByGroup(groupId, {cycleMode:false}) отключает зацикливание. addAction() наполняет меню действий; типы download, edit, share, print, info, delete имеют готовый текст, а download становится кнопкой скачивания."
tags: [bitrix, ui, viewer, php, javascript, actions]
---

# Группы файлов и действия ui.viewer

## Описание

Файлы одной записи объединяют в группу. Просмотрщик покажет стрелки для перехода между файлами, а если хотя бы у одного файла группы задан адрес миниатюры — еще и ленту миниатюр внизу окна.

## Границы

- Покрывает: `setGroupBy()`, `getGroupBy()`, `unsetGroupBy()`, `setOptionsByGroup()` с `cycleMode`, атрибуты `data-viewer-preview`, `data-unified-link`, `data-viewer-separate-item`, `addAction()` и `clearActions()`.
- Не покрывает: общий JavaScript API просмотрщика, точку отдачи файла.
- Смежное — `@docs/ui/data/viewer.md`; API — `@docs/ui/data/viewer-js.md`.

## Как выбрать

- Нужна лента миниатюр — `data-viewer-preview`; нужна постоянная ссылка — `data-unified-link`.
- Листание по кругу не нужно — `setOptionsByGroup()` с `cycleMode: false`.

## Параметры

- `setGroupBy($id)` — задает идентификатор группы и экранирует значение;
- `getGroupBy()` — возвращает идентификатор или `null`;
- `unsetGroupBy()` — убирает файл из группы.

Идентификатор группы должен быть уникальным на странице. При клике расширение ищет в документе все элементы с `data-viewer` и таким же `data-viewer-group-by`, собирает список и открывает просмотр с выбранного файла. Внутри группы работают клавиши: стрелка вправо и пробел — следующий файл, стрелка влево — предыдущий, `Esc` — закрытие.

По умолчанию список замкнут в кольцо. Отключить зацикливание: `BX.UI.Viewer.Instance.setOptionsByGroup('catalog-document-42', { cycleMode: false });` — тогда на первом и последнем файле стрелка скрывается.

Дополнительные атрибуты задают через `setAttribute()`:

- `data-viewer-preview` — адрес миниатюры для ленты внизу;
- `data-unified-link` — постоянная ссылка на файл, включает кнопку копирования ссылки;
- `data-viewer-separate-item` — метка файла, который показывают без окна просмотра; значение должно быть непустым.

Меню действий наполняет `addAction()`. Ключи: `type`, `id`, `text`, `action` (имя JavaScript-функции), `href`, `params`, `extension`, `className`, `items`, `disableBeforeLoaded`. Готовый текст есть у типов `download`, `edit`, `share`, `print`, `info`, `delete`. Действие `download` в меню не попадает: его `href` становится ссылкой кнопки скачивания. Для PDF действие `print` просмотрщик добавляет сам.

`clearActions()` убирает все действия, `getActions()` возвращает список.

## Пример

```php
<?php

use Bitrix\Main\UI\Viewer\ItemAttributes;

$groupId = 'catalog-document-42';

foreach ($documents as $document)
{
    $attributes =
        ItemAttributes::tryBuildByFileId($document['FILE_ID'], $document['URL'])
            ->setTitle($document['NAME'])
            ->setGroupBy($groupId)
    ;

    echo '<a href="#" ' . $attributes . '>' . htmlspecialcharsbx($document['NAME']) . '</a>';
}
```

```php
$attributes =
    ItemAttributes::tryBuildByFileId($fileId, $fileUrl)
        ->setTitle('Спецификация оборудования.pdf')
        ->addAction([
            'type' => 'delete',
            'action' => 'BX.Catalog.Viewer.Actions.remove',
            'params' => [
                'documentId' => $documentId,
            ],
            'extension' => 'catalog.viewer.actions',
        ])
;
```

```js
BX.namespace('BX.Catalog.Viewer.Actions');

BX.Catalog.Viewer.Actions.remove = function(item, params) {
    BX.ajax.runAction('catalog.document.delete', {
        data: { documentId: params.documentId },
    }).then(function() {
        BX.UI.Viewer.Instance.close();
    });
};
```

## Антипаттерны

### ❌ Неуникальный идентификатор группы
```php
// ПЛОХО: в группу попадут файлы другой записи
$attributes->setGroupBy('documents');
```
**Почему плохо:** просмотрщик собирает в группу все элементы документа с таким же `data-viewer-group-by`; повторяющийся идентификатор смешает файлы разных объектов.
**Как надо:** делать идентификатор уникальным, например `catalog-document-42`.

### ❌ Пустое значение data-viewer-separate-item
```php
// ПЛОХО: режим не включится
$attributes->setAttribute('data-viewer-separate-item', '');
```
**Почему плохо:** значение проверяется в JavaScript, где пустая строка ложна; файл откроется в обычном окне.
**Как надо:** передавать непустое значение, например `'Y'`.

### ❌ Обработчик действия без extension
```php
// ПЛОХО: функция может быть не объявлена к моменту клика
$attributes->addAction(['type' => 'delete', 'action' => 'BX.Catalog.Viewer.Actions.remove']);
```
**Почему плохо:** просмотрщик загружает расширение с обработчиком только по ключу `extension`; без него функция может быть не определена.
**Как надо:** указывать `extension` с расширением, где объявлен обработчик.

## Чек-лист

- [ ] Идентификатор группы уникален на странице?
- [ ] У действия с `action` указан `extension` с обработчиком?
- [ ] `data-viewer-separate-item` получает непустое значение?
- [ ] `cycleMode: false` задан, если листание по кругу не нужно?
- [ ] Действие `download` не добавляется в меню вручную?

## Связанные разделы

- @docs/ui/data/viewer.md — разметка ссылки.
- @docs/ui/data/viewer-js.md — JavaScript API и события.
- @docs/ui/data/viewer-formats.md — форматы и конвертация.
