---
title: "Виды сессий: неблокирующие, виртуальные, разделенные"
description: "Константы BX_SECURITY_SESSION_READONLY и BX_SECURITY_SESSION_VIRTUAL, их влияние на запись данных, и разделенный режим session mode=separated."
ai_summary: "Неблокирующая сессия включается константой BX_SECURITY_SESSION_READONLY до подключения ядра и не сохраняется в конце хита. Виртуальная сессия BX_SECURITY_SESSION_VIRTUAL создается в памяти и не сохраняется. Разделенный режим задают в настройках: mode=separated, lifetime и kernel=encrypted_cookies."
tags: [bitrix, sessions, performance, readonly, virtual, separated]
---

# Виды сессий: неблокирующие, виртуальные, разделенные

## Описание

Для ускорения производительности существует несколько видов сессий, которые можно использовать в зависимости от потребностей проекта.

**Неблокирующие сессии.** В проектах с множественными AJAX-запросами часто возникают блокировки хитов одного пользователя из-за ожидания блокировки сессии. Чтобы включить неблокирующую сессию, установите константу `BX_SECURITY_SESSION_READONLY` до подключения ядра продукта. После этого сессия читается из memcached или базы данных без ожидания блокировки. Внутри продукта эта функциональность используется, например, при отдаче файлов. При использовании этой константы сессия не будет записана по завершении хита: данные, сохраненные в рамках хита, потеряются.

**Виртуальные сессии.** Если сессия не нужна, используйте виртуальные сессии. Они создаются в памяти и не сохраняются. Для включения установите константу `BX_SECURITY_SESSION_VIRTUAL` до подключения ядра. Этот тип используется при обработке REST-запросов в продукте.

**Разделенный режим.** Чтобы включить разделенный режим сессии, внесите правки в `/bitrix/.settings.php`: измените `session[mode]` на `separated`, задайте время жизни `lifetime` в секундах (например, `14400` — 4 часа) и добавьте `'kernel' => 'encrypted_cookies'` в `handlers`, чтобы hot-данные хранились в зашифрованных cookies.

## Границы

- Покрывает: константы `BX_SECURITY_SESSION_READONLY` и `BX_SECURITY_SESSION_VIRTUAL`, разделенный режим `mode=separated` с `lifetime` и `kernel=encrypted_cookies`.
- Не покрывает: выбор хранилища сессий и работу с объектом сессии.
- Смежное — `@docs/framework/sessions/session-storage.md`; `@docs/performance/separated-session.md`.

## Как выбрать

- Хиты только читают сессию — `BX_SECURITY_SESSION_READONLY`; сессия не нужна — `BX_SECURITY_SESSION_VIRTUAL`; запись нужна — обычный режим.
- Горячие данные должны лежать в зашифрованных cookie — `mode=separated` с `kernel=encrypted_cookies`; обычное хранение — `mode=default`.

## Параметры

- `BX_SECURITY_SESSION_READONLY` — неблокирующее чтение без записи.
- `BX_SECURITY_SESSION_VIRTUAL` — сессия в памяти без сохранения.
- `session.mode` — `default` или `separated`.
- `session.lifetime` — время жизни в секундах.
- `session.handlers.kernel` — `encrypted_cookies`.

## Пример

```php
define('BX_SECURITY_SESSION_READONLY', true);
```

```php
return [
    // ...
    'session' => [
        'value' => [
            'mode' => 'separated',
            'lifetime' => 14400,
            'handlers' => [
                'kernel' => 'encrypted_cookies',
                'general' => [
                    'type' => 'file',
                ]
            ],
        ]
    ]
];
```

## Антипаттерны

### ❌ `BX_SECURITY_SESSION_READONLY` на страницах с записью в сессию
**Почему плохо:** сессия не сохраняется в конце хита, поэтому авторизация, корзина и другие изменения теряются.
**Как надо:** включать константу только для сценариев, где сессия нужна исключительно для чтения.

### ❌ Определение константы после подключения ядра
**Почему плохо:** ядро уже выбрало обработчик сессии, и константа не окажет действия.
**Как надо:** определять константу до подключения пролога.

## Чек-лист

- [ ] Константа режима определена до подключения пролога?
- [ ] `BX_SECURITY_SESSION_READONLY` не включена на страницах, которые пишут в сессию?
- [ ] В разделенном режиме заданы `mode`, `lifetime` и `kernel`?
- [ ] Для разделенного режима выбран `encrypted_cookies` для hot-данных?

## Связанные разделы

- @docs/framework/sessions/session-storage.md — варианты хранения.
- @docs/framework/request-lifecycle/prolog-before.md — открытие сессии.
- @docs/performance/separated-session.md — разделенный режим.
