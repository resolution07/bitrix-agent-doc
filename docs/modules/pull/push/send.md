---
title: "Отправка мобильного push-уведомления"
description: "Метод Push::add: поля message, expiry, tag, sub_tag, app_id, send_immediately и params, проверка результата."
ai_summary: "Push::add принимает module_id и непустой массив push. message задает текст, expiry — срок для push-сервиса, tag и sub_tag — метки отмены, app_id — приложение, send_immediately = Y снимает отсрочку. true не подтверждает доставку."
tags: [bitrix, pull, push, pushadd, expiry, tags]
---

# Отправка мобильного push-уведомления

## Описание

`Push::add($userId, ['module_id' => ..., 'push' => [...]])` возвращает `true`, когда модуль принял параметры для обработки, и `false`, если добавление отклонено: при отключенном push, некорректных получателях или неверной кодировке. Значение `true` не подтверждает регистрацию устройства, прием push-сервисом или отображение уведомления.

Поля `push`:

| Поле | Тип и значения | Назначение | При пропуске |
|---|---|---|---|
| `message` | `string`, UTF-8 | Текст уведомления | Пустая строка, текст не формируется |
| `expiry` | `int`, не меньше `0` | Срок жизни для push-сервиса в секундах | Задавайте явно |
| `tag` | `string`, до 255 символов | Метка группы для отмены | Пустая метка, отменить нельзя |
| `sub_tag` | `string`, до 255 символов | Метка для точной отмены | Пустая метка |
| `app_id` | `string` | Идентификатор приложения | `Bitrix24` |
| `send_immediately` | `'Y'` или `'N'` | `'Y'` переводит отложенный режим в немедленный | `'N'` |
| `params` | `array` или JSON-строка | Данные для мобильного приложения | `[]` |
| `type` | `string` | Код типа из схемы уведомлений модуля | Проверка настройки не выполняется |

В `CPushManager::AddQueue` значение `EXPIRY` по умолчанию равно `43200`. При вызове `Push::add` и `AddByUsers` задавайте `expiry` явно. Модуль принимает `expiry = 0`, но это не команда удаления или отмены: срок обрабатывает push-сервис.

Передавайте `tag` и `sub_tag` не длиннее 255 символов; пробелы по краям обрезаются. Предпочтительно передавать `push.params` массивом. При немедленной отправке строка передается как есть, а при отложенной агент декодирует ее как JSON; при ошибке заменяет пустой строкой.

## Границы

- Покрывает: `Push::add`, поля `message`, `expiry`, `tag`, `sub_tag`, `app_id`, `send_immediately`, `params`, `type` и смысл `true`.
- Не покрывает: тип уведомления и настройку пользователя, отложенную очередь.
- Тип уведомления — `@docs/modules/pull/push/notification-type.md`; очередь — `@docs/modules/pull/push/queue.md`.

## Параметры

- `$userId` — идентификатор получателя или массив идентификаторов.
- `module_id` — идентификатор отправителя.
- `push` — непустой массив полей уведомления.

## Пример

```php
<?php

use Bitrix\Main\Loader;
use Bitrix\Pull\Push;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php';

$APPLICATION->SetTitle('Отправка мобильного push-уведомления');

// Проверяем вход пользователя, подключение модуля и разрешение мобильного push
if (!$USER->IsAuthorized())
{
    echo '<p>Войдите под тестовым пользователем.</p>';
}
elseif (!Loader::includeModule('pull'))
{
    echo '<p>Не удалось подключить модуль pull.</p>';
}
elseif (!CPullOptions::GetPushStatus())
{
    echo '<p>Мобильные push-уведомления отключены на установке.</p>';
}
else
{
    // Получателя берем из сессии, а не из параметров формы
    $userId = (int)$USER->GetID();
    $appId = 'Bitrix24';
    // Общая метка объединяет уведомления отчета, дополнительная отмечает готовность
    $tag = 'example.reports.report.42';
    $subTag = 'example.reports.report.42.ready';
    $message = '';

    // Отправляем и отменяем уведомления только по POST
    if ($_SERVER['REQUEST_METHOD'] === 'POST')
    {
        // Проверяем, что форма отправлена в текущей сессии пользователя
        if (!check_bitrix_sessid())
        {
            $message = 'Сессия истекла. Обновите страницу и повторите действие.';
        }
        else
        {
            $action = $_POST['action'] ?? '';
            $result = false;

            if ($action === 'send')
            {
                // Передаем текст и метки, снимаем отсрочку отправки
                $result = Push::add($userId, [
                    'module_id' => 'example.reports',
                    'push' => [
                        'message' => 'Отчет 42 готов.',
                        'expiry' => 3600,
                        'tag' => $tag,
                        'sub_tag' => $subTag,
                        'app_id' => $appId,
                        'send_immediately' => 'Y',
                    ],
                ]);
            }
            elseif ($action === 'cancel_tag')
            {
                // Удаляем из очереди группу уведомлений текущего пользователя
                $result = CPushManager::DeleteFromQueueByTag(
                    $userId,
                    $tag,
                    $appId
                );
            }
            elseif ($action === 'cancel_sub_tag')
            {
                // Удаляем из очереди уведомления с дополнительной меткой готовности
                $result = CPushManager::DeleteFromQueueBySubTag(
                    $userId,
                    $subTag,
                    $appId
                );
            }

            // Результат API не подтверждает доставку или число удаленных записей
            if (!$result)
            {
                $message = 'Вызов API не выполнен. Проверьте действие и настройки.';
            }
            elseif ($action === 'send')
            {
                $message = 'API принял параметры. Это не подтверждение доставки.';
            }
            else
            {
                $message = 'Вызов отмены выполнен. Проверьте удаление записи из очереди.';
            }
        }
    }
    ?>
    <p>Получатель: <?= $userId ?></p>
    <p><?= htmlspecialcharsbx($message) ?></p>
    <form method="post">
        <?= bitrix_sessid_post() ?>
        <button type="submit" name="action" value="send">Отправить push</button>
        <button type="submit" name="action" value="cancel_tag">Отменить по TAG</button>
        <button type="submit" name="action" value="cancel_sub_tag">Отменить по SUB_TAG</button>
    </form>
    <?php
}

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/footer.php';
```

## Антипаттерны

### ❌ Использование `expiry = 0` как удаления уведомления
```php
// ПЛОХО: ноль не отменяет уведомление
Push::add($userId, [
    'module_id' => 'example.reports',
    'push' => ['message' => 'Отчет готов', 'expiry' => 0],
]);
```
**Почему плохо:** `expiry` задает срок жизни для push-сервиса и не удаляет запись из очереди и не отзывает уже показанное уведомление.
**Как надо:** для отмены использовать `DeleteFromQueueByTag()` или `DeleteFromQueueBySubTag()`.

### ❌ Повтор POST для проверки доставки
**Почему плохо:** каждое нажатие может отправить еще одно уведомление; теги не защищают от повторной отправки.
**Как надо:** проверять результат на устройстве и не повторять форму без необходимости.

### ❌ Передача произвольного URL в `push.params`
**Почему плохо:** формат и действие при открытии задает приложение, автоматический переход не гарантируется.
**Как надо:** согласовать структуру `params` с мобильным приложением.

## Чек-лист

- [ ] `push` — непустой массив, `module_id` задан?
- [ ] `expiry` задан явно и не используется как отмена?
- [ ] `tag` и `sub_tag` не длиннее 255 символов?
- [ ] `push.params` передан массивом?
- [ ] `true` не трактуется как подтверждение доставки?
- [ ] Для пользовательской настройки типа передан `type`?

## Связанные разделы

- @docs/modules/pull/push/notification-type.md — тип уведомления и настройки.
- @docs/modules/pull/push/queue.md — отложенная отправка и отмена.
