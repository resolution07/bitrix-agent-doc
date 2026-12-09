---
title: "Очередь актуализации и стоимость преобразования"
description: "Очередь ActualizeQueue, режимы Task, стоимость преобразования PDF и JPG и повторная проверка вместо новой генерации."
ai_summary: "Массовую актуализацию передают в ActualizeQueue через Task с режимами QUEUE, BACKGROUND, IMMEDIATELY. Очередь хранит одно задание на документ и не хранит статус. PDF и JPG создают только при необходимости, повторно проверяя getFile(false)."
tags: [bitrix, documentgenerator, actualizequeue, queue, transformer, performance]
---

# Очередь актуализации и стоимость преобразования

## Описание

Метод `Document::actualize()` повторно получает данные провайдера, обрабатывает
тело и заменяет исходный файл. Прямой вызов работает в текущем PHP-запросе.
Используйте его, когда результат нужен в текущем сценарии и время генерации
укладывается в ограничения. Не запускайте прямую актуализацию большого списка
в одном веб-запросе.

Для массовой актуализации используйте сервис
`Bitrix\DocumentGenerator\Service\ActualizeQueue`. Получите сервис из
`ServiceLocator`, создайте объект `Task` и передайте его в `addTask()`.
До постановки проверьте право пользователя на исходный объект: очередь передает
идентификатор в `actualize()`, но не вызывает `Document::hasAccess()`.

| Режим | Константа | Поведение |
|---|---|---|
| Очередь | `Task::ACTUALIZATION_POSITION_QUEUE` | Сохраняет задание, агент выбирает первые по времени |
| Фоновая задача | `Task::ACTUALIZATION_POSITION_BACKGROUND` | Сохраняет задание и добавляет обработку в фон запроса |
| Немедленно | `Task::ACTUALIZATION_POSITION_IMMEDIATELY` | Обрабатывает ранее сохраненное задание в текущем запросе |

Очередь хранит не более одного отложенного задания на идентификатор документа.
Повторный `addTask()` в режиме очереди не добавляет вторую запись и не обновляет
пользователя или время первого задания.

Модуль `transformer` создает PDF и JPG асинхронно. Если приложению достаточно
DOCX или TXT, передайте `false` в `getFile()`, `update()` или `actualize()`.
Не вызывайте `update()` ради отсутствующего PDF: `getFile(true)` поставит только
недостающие форматы.

## Границы

- Покрывает: сервис `ActualizeQueue`, объект `Task`, режимы `QUEUE`, `BACKGROUND`, `IMMEDIATELY`, одно задание на документ и отсутствие статуса.
- Не покрывает: прямой вызов `actualize()` и создание PDF и JPG.
- Прямая актуализация — `@docs/modules/documentgenerator/documents/update-and-actualize.md`; преобразование — `@docs/modules/documentgenerator/files/pdf-jpg.md`.

## Как выбрать

- Результат нужен в текущем сценарии — прямой вызов `actualize()`.
- Нужна массовая актуализация — `ActualizeQueue` с объектом `Task`.
- Задание должно выполниться сразу в текущем запросе — режим `ACTUALIZATION_POSITION_IMMEDIATELY`.
- Обработка допустима после ответа — режим `ACTUALIZATION_POSITION_BACKGROUND`.

## Параметры

- `ServiceLocator` — сервис `documentgenerator.service.actualizeQueue`.
- `Task($documentId)` — задание актуализации.
- `setUserId($userId)` — инициатор.
- `setPosition()` — режим запуска.
- `addTask($task)` — постановка задания.
- `ActualizeQueue::process()` — обработчик агента.

## Пример

```php
use Bitrix\DocumentGenerator\Service\ActualizeQueue\Task;
use Bitrix\Main\DI\ServiceLocator;

$queue = ServiceLocator::getInstance()->get(
    'documentgenerator.service.actualizeQueue'
);

$task =
    (new Task($documentId))
        ->setUserId($userId)
        ->setPosition(Task::ACTUALIZATION_POSITION_QUEUE)
;
$queue->addTask($task);
```

## Антипаттерны

### ❌ Ожидание статуса задания от очереди
**Почему плохо:** штатная очередь не хранит статус выполнения и ошибки, задание удаляется до загрузки документа. Автоматического повтора нет.
**Как надо:** сопоставлять журнал постановки с `updateTime` документа и повторно добавлять задание после устранения причины.

### ❌ Повторный `addTask()` для получения последнего состояния
**Почему плохо:** второе задание не создается, пользователь и время первого не обновляются.
**Как надо:** дождаться обработки существующего задания или объединить изменения в своем модуле.

## Чек-лист

- [ ] Право пользователя на исходный объект проверено до `addTask()`?
- [ ] Для массовой актуализации используется `ActualizeQueue`, а не прямой вызов в цикле?
- [ ] Приложение не ожидает от очереди статус выполнения или ошибки?
- [ ] Повторный `addTask()` не используется для обновления состояния задания?
- [ ] Если PDF и JPG не нужны, в `getFile()`, `update()` или `actualize()` передано `false`?

## Связанные разделы

- @docs/modules/documentgenerator/documents/update-and-actualize.md — прямой вызов `actualize()`.
- @docs/modules/documentgenerator/files/pdf-jpg.md — постановка преобразования.
- @docs/modules/documentgenerator/performance/diagnostics.md — диагностика очереди.
- @docs/modules/documentgenerator/permissions/documents.md — права в фоне.
