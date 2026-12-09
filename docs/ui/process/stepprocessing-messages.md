---
title: "Подписи диалога ui.stepprocessing"
description: "Параметр messages в ui.stepprocessing: DialogTitle, DialogSummary, кнопки, WaitingResponse, RequestError, AuthError и сборка процесса из PHP через Json::encode."
ai_summary: "messages задает тексты диалога: DialogTitle и DialogSummary (без значений по умолчанию), DialogStartButton, DialogStopButton, DialogCloseButton, WaitingResponse, RequestCanceling, RequestCanceled, RequestCompleted, RequestError, AuthError, DialogExportDownloadButton, DialogExportClearButton. Ключи накладываются поверх значений по умолчанию."
tags: [bitrix, ui, stepprocessing, javascript, php, localization]
---

# Подписи диалога ui.stepprocessing

## Описание

Параметр `messages` задает тексты диалога и служебные сообщения процесса. Переданные ключи расширение накладывает поверх значений по умолчанию, поэтому задавать можно только часть подписей. Подписи копируются в диалог при его создании, поэтому `setMessage()` и `setMessages()` работают только до первого `showDialog()`.

## Границы

- Покрывает: параметр `messages`, ключи `DialogTitle`, `DialogSummary`, кнопки, `WaitingResponse`, `RequestError`, `AuthError` и сборку процесса из PHP через `Json::encode`.
- Не покрывает: поля параметров запуска, состояния и обработчики.
- Смежное — `@docs/ui/process/stepprocessing.md`; `@docs/ui/process/stepprocessing-state.md`.

## Параметры

| Ключ | По умолчанию | Где видит пользователь |
| --- | --- | --- |
| `DialogTitle` | Значения нет | Заголовок окна |
| `DialogSummary` | Значения нет | Текст в окне до запуска |
| `DialogStartButton` | Выполнить | Кнопка запуска |
| `DialogStopButton` | Остановить | Кнопка остановки |
| `DialogCloseButton` | Закрыть | Кнопка закрытия окна |
| `WaitingResponse` | Пожалуйста, подождите... | Текст шага без поля `title` |
| `RequestCanceling` | Отменяю... | Текст, пока идет запрос отмены |
| `RequestCanceled` | Отменено | Текст после завершения отмены |
| `RequestCompleted` | Выполнено | Текст после завершения, если последний ответ не вернул `SUMMARY` |
| `RequestError` | При выполнении запроса произошла ошибка | Текст ошибки, когда контроллер не вернул своей |
| `AuthError` | Ваша сессия истекла, повторите попытку авторизации | Текст ошибки при ответе `401` |
| `DialogExportDownloadButton` | Скачать файл | Кнопка скачивания готового файла |
| `DialogExportClearButton` | Удалить файл | Кнопка удаления готового файла |

Ключи `DialogTitle` и `DialogSummary` значения по умолчанию не имеют: без них окно открывается без заголовка и без вводного текста. Задавайте оба.

## Пример

```php
<?php

use Bitrix\Main\Localization\Loc;
use Bitrix\Main\Web\Json;

?>
<script>
    BX.UI.StepProcessing.ProcessManager.create(<?= Json::encode([
        'id' => 'documentExport',
        'controller' => 'my:content.DocumentExport',
        'messages' => [
            'DialogTitle' => Loc::getMessage('MY_CONTENT_EXPORT_TITLE'),
            'DialogSummary' => Loc::getMessage('MY_CONTENT_EXPORT_SUMMARY'),
            'RequestCompleted' => Loc::getMessage('MY_CONTENT_EXPORT_COMPLETED'),
        ],
        'queue' => [
            [
                'action' => 'export',
                'title' => Loc::getMessage('MY_CONTENT_EXPORT_STEP'),
            ],
        ],
    ]) ?>);
</script>
```

Так процесс собирают из PHP: параметры готовят массивом, переводят в JSON и передают в `create()`. Тексты берут из языковых файлов, поэтому диалог переводится вместе с остальным интерфейсом.

## Антипаттерны

### ❌ Процесс без DialogTitle и DialogSummary
```js
// ПЛОХО: окно без заголовка и вводного текста
ProcessManager.create({ id: 'export', controller: 'my:content.Export', queue });
```
**Почему плохо:** у этих ключей нет значений по умолчанию, поэтому пользователь не поймет, что за операция запускается.
**Как надо:** задавать оба текста в `messages`.

### ❌ setMessage() после showDialog()
```js
// ПЛОХО: подпись в открытом окне не изменится
process.showDialog();
process.setMessage('DialogTitle', 'Новая выгрузка');
```
**Почему плохо:** подписи копируются в диалог при создании, и сеттеры меняют окно только до первого `showDialog()`.
**Как надо:** задавать подписи в `messages` при создании процесса.

### ❌ Незакодированный JSON при сборке из PHP
```php
<!-- ПЛОХО: кавычки сломают скрипт -->
BX.UI.StepProcessing.ProcessManager.create(<?= $json ?>);
```
**Почему плохо:** параметры содержат строки с кавычками; без `Json::encode()` разметка скрипта ломается.
**Как надо:** передавать `Json::encode($options)` и брать тексты из `Loc::getMessage()`.

## Чек-лист

- [ ] `DialogTitle` и `DialogSummary` заданы?
- [ ] `setMessage()` вызывается до первого `showDialog()`?
- [ ] Параметры из PHP переданы через `Json::encode()`?
- [ ] Тексты взяты из `Loc::getMessage()`?
- [ ] Переданные ключи `messages` не дублируют значения по умолчанию без причины?

## Связанные разделы

- @docs/ui/process/stepprocessing.md — обзор и запуск.
- @docs/ui/process/stepprocessing-options.md — параметры процесса.
- @docs/ui/process/stepprocessing-state.md — состояния и ошибки.
