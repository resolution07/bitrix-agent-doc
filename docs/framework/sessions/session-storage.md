---
title: "Конфигурация хранения сессий"
description: "Секция session в .settings.php: файлы, Redis и Redis-кластер, Memcache и кластер, база данных MySQL, а также lifetime и ignoreSessionStartErrors."
ai_summary: "Ядро поддерживает четыре варианта хранения сессии: файлы, Redis, база данных и Memcache. Способ задают секцией session в .settings.php, по умолчанию используется файловый. Дополнительно настраивают lifetime, mode, regenerateIdAfterLogin и ignoreSessionStartErrors."
tags: [bitrix, sessions, redis, memcache, database, settings]
---

# Конфигурация хранения сессий

## Описание

Ядро поддерживает четыре варианта хранения данных сессии: файлы, Redis, база данных и Memcache. Способ хранения указывается в файле `/bitrix/.settings.php` в секции `session`. По умолчанию секция `session` может отсутствовать, и тогда используется файловый метод хранения. Чтобы изменить способ, добавьте секцию вручную.

При выборе способа учитывайте масштаб проекта и нагрузку на сервер. Для небольших проектов может быть достаточно хранения в файлах. Для крупных систем с высокой нагрузкой стоит рассмотреть Redis или Memcache, чтобы повысить скорость доступа к данным и эффективнее управлять ресурсами.

Для Redis в режиме cluster добавьте `servers` одним из двух способов: мультимастер кластер (N мастеров, у каждого могут быть слейвы) или обычный кластер (1 мастер и N слейвов). Для Memcache кластер создается настройкой `servers` с адресами и весами.

При хранении в базе данных MySQL данные хранятся в таблице `b_user_session`.

Дополнительные настройки: `lifetime` задает время жизни сессии в секундах; `mode` — `default` или `separated`; `regenerateIdAfterLogin` отвечает за перегенерацию `session_id()` после успешного входа (по умолчанию `false`); `ignoreSessionStartErrors` при значении `true` игнорирует фатальные ошибки старта сессии, например ошибку подключения к серверу хранения. При этом хит продолжит работать без сессии, а ошибки будут записываться только в лог.

## Границы

- Покрывает: секцию `session` в `.settings.php`, типы `file`, `redis`, `memcache`, `database`, кластеры и `lifetime`, `regenerateIdAfterLogin`, `ignoreSessionStartErrors`.
- Не покрывает: режимы readonly и virtual, а также API работы с сессией.
- Смежное — `@docs/framework/sessions/session-modes.md`; `@docs/database/configuration/redis-connections.md`.

## Как выбрать

- Один сервер, небольшая нагрузка — файловое хранение; несколько серверов — общее хранилище: Redis, Memcache или база.
- Нужна перегенерация `session_id()` после входа — `regenerateIdAfterLogin`; идентификатор должен сохраняться — оставить `false`.

## Параметры

- `session.handlers.general.type` — `file`, `redis`, `memcache` или `database`.
- `session.handlers.general.host` / `port` — адрес и порт сервера.
- `session.handlers.general.servers` — список серверов кластера.
- `session.lifetime` — время жизни в секундах.
- `session.regenerateIdAfterLogin` — перегенерация идентификатора после входа.
- `session.ignoreSessionStartErrors` — игнорировать ошибки старта сессии.

## Пример

```php
// bitrix/.settings.php
return [
    // ...
    'session' => [
        'value' => [
            'mode' => 'default',
            'handlers' => [
                'general' => [
                    'type' => 'redis',
                    'port' => '6379',
                    'host' => '127.0.0.1',
                ],
            ],
        ],
    ]
];
```

```php
// bitrix/.settings.php
return [
    // ...
    'session' => [
        'value' => [
            'mode' => 'default',
            'handlers' => [
                'general' => [
                    'type' => 'database',
                ],
            ],
        ]
    ]
];
```

## Антипаттерны

### ❌ `ignoreSessionStartErrors => true` как постоянная настройка
**Почему плохо:** сайт молча работает без сессии, и пользователи теряют авторизацию без видимой причины.
**Как надо:** включать опцию только временно для диагностики и устранять причину недоступности хранилища.

### ❌ Файловые сессии на нескольких серверах
**Почему плохо:** каждый сервер хранит свои файлы, поэтому пользователь теряет сессию при переключении балансировщиком.
**Как надо:** использовать общее хранилище — Redis, Memcache или базу данных.

## Чек-лист

- [ ] Тип хранилища задан в `session.handlers.general.type`?
- [ ] Для нескольких серверов выбрано общее хранилище, а не файлы?
- [ ] `ignoreSessionStartErrors` не включен постоянно?
- [ ] `lifetime` задан и соответствует политике безопасности?
- [ ] Для кластера Redis перечислены `servers`?

## Связанные разделы

- @docs/framework/sessions/session-basics.md — работа с сессией.
- @docs/framework/sessions/session-modes.md — режимы сессии.
- @docs/database/configuration/redis-connections.md — подключение Redis.
