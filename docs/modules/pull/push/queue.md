---
title: "Отложенная очередь и отмена уведомлений"
description: "Режимы CPushManager, метод AddQueue, SEND_DEFERRED и удаление уведомлений по TAG и SUB_TAG с границами отмены."
ai_summary: "Push::add буферизует данные запроса, затем CPushManager может сохранить уведомление в очередь для SendAgent. Режимы: SEND_IMMEDIATELY, SEND_DEFERRED, SEND_SKIP, RECORD_NOT_FOUND. Отмена удаляет только записи очереди."
tags: [bitrix, pull, push, queue, cpuchmanager, cancellation]
---

# Отложенная очередь и отмена уведомлений

## Описание

У отправки два этапа ожидания. Сначала `Push::add` сохраняет данные в буфере текущего PHP-запроса; в обычной странице модуль планирует их обработку фоновой задачей приложения. После обработки `CPushManager` может сохранить уведомление в отложенную очередь, которую разбирает агент `CPushManager::SendAgent`.

Не завершайте выполнение примера сразу после `Push::add` — сохраните подключение `footer.php`. Фоновая задача текущего запроса выполняется при завершении приложения и отличается от агента, обрабатывающего сохраненную очередь в последующих запусках.

| Режим `CPushManager` | Что происходит |
|---|---|
| `SEND_IMMEDIATELY` | Модуль готовит немедленную отправку текста |
| `SEND_IMMEDIATELY_SILENT` | Отправка без обычного звука, если звук не задан явно |
| `SEND_DEFERRED` | Текст остается в отложенной очереди; служебные данные могут уйти |
| `SEND_SKIP` | Текст исключается, служебные данные могут отправляться |
| `RECORD_NOT_FOUND` | Нет подходящей записи: нет устройства или push отключен |

Значение `send_immediately = 'Y'` снимает отсрочку `SEND_DEFERRED`, но не создает устройство и не отменяет запрет отправки. Обработчик `OnBeforeSendPush` также может изменить режим. Агент обрабатывает очередь порциями; момент запуска зависит от настройки агентов, поэтому не рассчитывайте на фиксированное число секунд.

Для отмены используйте `DeleteFromQueueByTag` для группы и `DeleteFromQueueBySubTag` для отдельной метки. `SUB_TAG` не является вторым условием к `TAG`: метод ищет записи только по пользователю и значению `SUB_TAG`. Задавайте метки с префиксом приложения и идентификатором объекта.

## Границы

- Покрывает: буфер `Push::add`, режимы `CPushManager`, `AddQueue`, `SEND_DEFERRED` и отмену через `DeleteFromQueueByTag`, `DeleteFromQueueBySubTag`.
- Не покрывает: диагностику режимов и работу агента `SendAgent` в обслуживании.
- Диагностика — `@docs/modules/pull/push/troubleshooting.md`; агент — `@docs/modules/pull/maintenance/load-and-agents.md`.

## Как выбрать

- Уведомление должно уйти сразу — `send_immediately = 'Y'` или `SEND_IMMEDIATELY`.
- Нужна отложенная отправка — прямой `CPushManager::AddQueue` с `SEND_DEFERRED`.
- Нужно отменить группу — `DeleteFromQueueByTag`; одно уведомление — `DeleteFromQueueBySubTag`.

## Параметры

- `AddQueue([...])` — прямая постановка в очередь с полями в верхнем регистре.
- `SEND_IMMEDIATELY`, `SEND_DEFERRED` — управление режимом.
- `SKIP_USERS` — исключаемые пользователи.
- `BADGE = -1` — расчет счетчика модулем.
- `DeleteFromQueueByTag($userId, $tag, $appId)`.
- `DeleteFromQueueBySubTag($userId, $subTag, $appId)`.

## Пример

```php
// Обращаемся к менеджеру напрямую, чтобы проверить отложенную очередь
$manager = new CPushManager();
$result = $manager->AddQueue([
    'USER_ID' => $userId,
    'SKIP_USERS' => [],
    'MESSAGE' => 'Отчет 42 готов.',
    'PARAMS' => [],
    'ADVANCED_PARAMS' => [],
    'BADGE' => -1,
    'SOUND' => '',
    'EXPIRY' => 3600,
    'TAG' => $tag,
    'SUB_TAG' => $subTag,
    'APP_ID' => $appId,
    // Переводим немедленные режимы в отложенный, чтобы проверить отмену
    'SEND_IMMEDIATELY' => 'N',
    'SEND_DEFERRED' => 'Y',
]);
```

```php
$result = CPushManager::DeleteFromQueueBySubTag(
    $userId,
    $subTag,
    $appId
);
```

## Антипаттерны

### ❌ `send_deferred` внутри массива `push`
```php
// ПЛОХО: поле не передается в AddQueue
Push::add($userId, [
    'module_id' => 'example.reports',
    'push' => ['message' => 'Готово', 'send_deferred' => 'Y'],
]);
```
**Почему плохо:** `Bitrix\Pull\Event` не передает это поле, и режим не меняется.
**Как надо:** проверять отложенную очередь прямым вызовом `CPushManager::AddQueue` с `SEND_DEFERRED`.

### ❌ Отмена сразу после `Push::add` в том же запросе
```php
// ПЛОХО: уведомление еще в буфере запроса
Push::add($userId, $push);
CPushManager::DeleteFromQueueByTag($userId, $tag, $appId);
```
**Почему плохо:** методы удаляют записи отложенной очереди, но не буфер текущего запроса.
**Как надо:** отменять после того, как запись попала в очередь, и проверять удаление отдельным запросом.

### ❌ Проверка числа удаленных записей по результату
**Почему плохо:** `true` возвращается, даже если совпадающих записей уже нет.
**Как надо:** подтверждать удаление через отладчик или отсутствие уведомления на устройстве.

## Чек-лист

- [ ] После `Push::add` запрос не завершается и `footer.php` подключен?
- [ ] `send_deferred` не передается внутри массива `push`?
- [ ] Режим задан через `AddQueue`, если нужен `SEND_DEFERRED`?
- [ ] Отмена выполняется после попадания записи в очередь?
- [ ] Метки `tag` и `sub_tag` имеют префикс приложения и ID объекта?
- [ ] Удаление подтверждено отсутствием уведомления, а не `true`?

## Связанные разделы

- @docs/modules/pull/push/troubleshooting.md — диагностика режимов.
- @docs/modules/pull/maintenance/load-and-agents.md — агент `SendAgent`.
