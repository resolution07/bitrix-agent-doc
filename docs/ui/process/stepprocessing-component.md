---
title: "Компонент и произвольные действия процесса"
description: "Конечная точка ui.stepprocessing: параметры component и componentMode class или ajax, метод callAction для одиночных запросов и отдача готового файла."
ai_summary: "Вместо controller процесс может использовать component с режимом class или ajax; при обоих параметрах приоритет у controller. Действия компонента возвращают тот же массив ответа. callAction(name) отправляет одиночный запрос вне очереди с новым токеном — так удаляют файл действием clear."
tags: [bitrix, ui, stepprocessing, php, component, ajax]
---

# Компонент и произвольные действия процесса

## Описание

Вместо контроллера конечной точкой запроса может быть компонент. Тогда вместо `controller` задают `component` с именем компонента и `componentMode` с режимом вызова: `class` — действие класса компонента (по умолчанию), `ajax` — действие из файла `ajax.php`. Если заданы оба параметра, расширение использует `controller`, а `component` не читает.

Действия компонента возвращают такой же массив, что и действия контроллера. Отличается только адрес запроса: расширение отправляет его методом `BX.ajax.runComponentAction()`.

Метод `callAction(name)` отправляет одиночный запрос к действию с этим именем, минуя очередь шагов. Расширение создает новый токен процесса, поэтому контроллер получит запрос как начало новой операции. Метод нужен для действий, которые не входят в основную операцию: удалить собранный файл, снять блокировку, проверить готовность данных. Именно им расширение удаляет файл по кнопке в диалоге.

## Границы

- Покрывает: конечную точку `component`, режимы `componentMode` `class` и `ajax`, метод `callAction(name)` и отдачу готового файла через `DOWNLOAD_LINK`.
- Не покрывает: параметры процесса и очередь шагов.
- Смежное — `@docs/ui/process/stepprocessing.md`; `@docs/ui/process/stepprocessing-queue.md`.

## Как выбрать

- Действие лежит в классе компонента — задайте `componentMode: 'class'`.
- Действие лежит в `ajax.php` — задайте `componentMode: 'ajax'`.
- Нужен одиночный запрос вне очереди — вызывайте `callAction(name)`.

## Параметры

- `component` — имя компонента, к действиям которого идут запросы шагов.
- `componentMode` — `class` или `ajax`.
- `callAction(name)` — одиночный запрос к действию; ответ разбирается по общим правилам, `STATUS = PROGRESS` заставит повторять запрос до `COMPLETED`.

Готовый файл: последний ответ возвращает `DOWNLOAD_LINK`, и диалог заменяет кнопки на скачивание, удаление файла и закрытие. Кнопка удаления вызывает действие `clear` у контроллера последнего шага.

## Пример

```js
ProcessManager.create({
    id: 'documentExport',
    component: 'my:content.document.list',
    componentMode: 'ajax',
    queue: [{ action: 'export' }],
});
```

```js
ProcessManager.get('documentExport').callAction('clear');
```

```php
return [
    'STATUS' => 'COMPLETED',
    'PROCESSED_ITEMS' => $state['processed'],
    'TOTAL_ITEMS' => $state['total'],
    'SUMMARY' => 'Файл готов',
    'FILE_NAME' => 'documents.csv',
    'DOWNLOAD_LINK' => $downloadLink,
];
```

Ссылку обычно ведут на отдельное действие того же контроллера, которое отдает файл ответом `\Bitrix\Main\Engine\Response\File`. Подписи кнопок задают ключами `DOWNLOAD_LINK_NAME` и `CLEAR_LINK_NAME` в ответе или сообщениями `DialogExportDownloadButton` и `DialogExportClearButton`.

## Антипаттерны

### ❌ componentMode: ajax без файла ajax.php
```js
// ПЛОХО: действие не найдется
ProcessManager.create({ component: 'my:content.list', componentMode: 'ajax', queue });
```
**Почему плохо:** в режиме `ajax` расширение вызывает действие из файла `ajax.php` компонента; без него запрос завершится ошибкой.
**Как надо:** использовать режим `class` или добавлять `ajax.php` с нужным действием.

### ❌ callAction() для шагов основной операции
```js
// ПЛОХО: процесс не увидит прогресс и очередь
process.callAction('export');
```
**Почему плохо:** метод минует очередь шагов и создает новый токен, поэтому контроллер воспримет запрос как начало новой операции, а диалог не получит цикл шагов.
**Как надо:** запускать операцию через `start()`, а `callAction()` оставлять для вспомогательных действий.

### ❌ Ожидание приоритета component
```js
// ПЛОХО: component будет проигнорирован
ProcessManager.create({ controller: 'my:content.Export', component: 'my:content.list', queue });
```
**Почему плохо:** при обоих параметрах расширение использует `controller`, а `component` не читает.
**Как надо:** задавать только один параметр конечной точки.

## Чек-лист

- [ ] Задан только один параметр конечной точки: `controller` или `component`?
- [ ] Для `componentMode: 'ajax'` в компоненте есть `ajax.php`?
- [ ] `callAction()` используется только для вспомогательных действий?
- [ ] Ответ действия возвращает `DOWNLOAD_LINK` для готового файла?
- [ ] Подписи кнопок заданы через `DOWNLOAD_LINK_NAME` и `CLEAR_LINK_NAME`?

## Связанные разделы

- @docs/ui/process/stepprocessing.md — обзор и запуск.
- @docs/ui/process/stepprocessing-queue.md — очередь и ответы действий.
- @docs/ui/process/stepprocessing-options.md — параметры процесса.
