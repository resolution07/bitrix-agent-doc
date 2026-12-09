---
title: "Сравнение с другими фреймворками: фон и события"
description: "Агенты вместо планировщика, очереди через Main\\Messenger, EventManager и CLI php bitrix.php в сравнении с Laravel, Symfony и Yii."
ai_summary: "Задачи по расписанию в Bitrix реализуют агенты: функции или классы модуля с регистрацией через CAgent::AddAgent, запуск на хитах или через cron. Очереди работают через Main\\Messenger, события — через EventManager, CLI — через php bitrix.php на основе Symfony Console."
tags: [bitrix, about, comparison, agents, queues, events, cli]
---

# Сравнение с другими фреймворками: фон и события

## Описание

Фоновые задачи, события и консольные команды есть в любом современном фреймворке, но в Bitrix Framework они называются иначе. Понимание соответствий помогает быстрее переносить опыт и выбирать правильный инструмент.

## Границы

- Покрывает: агенты (`CAgent::AddAgent()`, `run()`, `make:agent`), очереди `\Bitrix\Main\Messenger`, события `\Bitrix\Main\EventManager`, CLI `php bitrix.php` и `@bitrix/cli`.
- Не покрывает: установку и удаление модуля, HTTP-слой и контроллеры.
- Смежное — `@docs/get-started/modules/installer.md`, `@docs/about/comparison/http-layer.md`.

## Как выбрать

- Нужна задача по расписанию на проекте с трафиком — агент через `CAgent::AddAgent()`.
- Нужна гарантированная периодичность независимо от посещений — cron, а не только запуск на хитах.
- Задачу можно отложить и выполнить асинхронно — очередь `\Bitrix\Main\Messenger`.
- Нужна реакция на действие в коде — событие через `\Bitrix\Main\EventManager`.

## Параметры

**Задачи по расписанию.** В Bitrix Framework для этого используют агенты — PHP-функции или статические методы классов модуля. Агенты регистрируют через `CAgent::AddAgent()` и запускают на хитах при посещении сайта или через cron.

Для кода в D7 создайте класс в папке `lib` модуля: статический метод `run()` возвращает строку вызова для следующего запуска. Команда `make:agent` создает класс и выводит PHP-код регистрации.

Laravel и Yii запускают задачи через cron, в Symfony планированием управляет `scheduler`.

| Фреймворк | Реализация задач |
|-----------|------------------|
| Bitrix | Функции или классы агентов в модуле, `CAgent::AddAgent()`, `make:agent` |
| Yii | Консольные команды (`yii migrate`) + cron |
| Laravel | `app/Console/Kernel.php` (`$schedule->command()`) |
| Symfony | Компонент `scheduler` |

**Очереди.** Позволяют откладывать выполнение задач. В Bitrix используется класс `\Bitrix\Main\Messenger`. Это похоже на `yii\queue` в Yii и `symfony/messenger` в Symfony; Laravel использует `queue:work` и Horizon.

| Фреймворк | Реализация очередей |
|-----------|---------------------|
| Bitrix | `\Bitrix\Main\Messenger` |
| Yii | `yii\queue\Redis` и другие драйверы |
| Laravel | `php artisan queue:work` + Horizon |
| Symfony | Компонент `symfony/messenger` |

**События и обработчики.** События позволяют одному участку кода реагировать на действия другого. В Bitrix Framework события создают через `\Bitrix\Main\EventManager` с регистрацией обработчиков по коду события. Это аналогично `Event::listen()` в Laravel, `EventDispatcher` в Symfony и `Yii::$app->on()` в Yii.

| Фреймворк | Реализация событий |
|-----------|--------------------|
| Bitrix | `\Bitrix\Main\EventManager` |
| Yii | `Yii::$app->on()` |
| Laravel | `Event::listen()` |
| Symfony | `EventDispatcher`, `kernel.event_listener` |

**CLI.** Консольные команды запускают через `php bitrix.php` из папки `/bitrix/`. Инструмент основан на Symfony Console и соответствует `php artisan` в Laravel; команды имеют доступ к ядру и API. Пакет `@bitrix/cli` используют для сборки JS-расширений.

| Фреймворк | CLI инструменты |
|-----------|-----------------|
| Bitrix | `php bitrix.php` на основе Symfony Console |
| Yii | `./yii`, например `yii migrate` |
| Laravel | `php artisan` |
| Symfony | `bin/console` |

## Пример

Регистрация агента и запуск команды:

```php
CAgent::AddAgent(
    '\\My\\Module\\Agent::run();',
    'my.module',
    'N',
    3600
);
```

```bash
php bitrix.php
```

## Антипаттерны

### ❌ Агенты без привязки к модулю
**Почему плохо:** при удалении модуля агенты остаются и вызывают несуществующие классы, засоряя очередь.
**Как надо:** передавать идентификатор модуля в `CAgent::AddAgent()` и удалять агенты в `UnInstallAgents()`.

### ❌ Тяжелая работа только на хитах
**Почему плохо:** при низкой посещаемости агенты не выполняются вовремя, а при высокой — создают нагрузку на запросы пользователей.
**Как надо:** переводить фоновые задачи на cron и использовать очередь `Messenger`.

## Чек-лист

- [ ] В `CAgent::AddAgent()` передан идентификатор модуля?
- [ ] Агенты удаляются в `UnInstallAgents()` модуля?
- [ ] Тяжелые задачи вынесены на cron, а не выполняются только на хитах?
- [ ] Для отложенных задач используется `\Bitrix\Main\Messenger`, а не синхронный вызов?
- [ ] Обработчики событий зарегистрированы через `\Bitrix\Main\EventManager`, а не прямым вызовом?

## Связанные разделы

- @docs/about/comparison/http-layer.md — контроллеры, роутинг, middleware.
- @docs/about/comparison/data-and-messaging.md — ORM, email и интеграции.
- @docs/get-started/modules/installer.md — установка и удаление модуля.
