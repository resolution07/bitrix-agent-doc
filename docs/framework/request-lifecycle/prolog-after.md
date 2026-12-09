---
title: "Эпилог и завершение запроса"
description: "Этапы после тела страницы: подключение подвала, события OnEpilog и OnEndBufferContent, отправка ответа, OnAfterEpilog и запуск фоновых задач."
ai_summary: "Эпилог подключает footer.php, затем выполняет OnEpilog, завершает буферизацию в EndBufferContent с событием OnEndBufferContent, отправляет ответ через Application::end() и выполняет OnAfterEpilog. После этого запускаются агенты, почтовые события и закрываются соединения."
tags: [bitrix, request-lifecycle, epilog, events, background-jobs]
---

# Эпилог и завершение запроса

## Описание

Визуальная часть эпилога — файл `/bitrix/modules/main/include/epilog_before.php`. На этом этапе подключаются элементы, которые завершают визуальное оформление страницы, например подвал сайта. Ядро подключает `footer.php` из текущего шаблона сайта. Этап пропускается при обработке запроса через AJAX-контроллер.

Служебная часть эпилога — файл `/bitrix/modules/main/include/epilog_after.php`. На завершающем этапе система завершает буферизацию и работу приложения, освобождает ресурсы.

Основные процессы:

1. Выполнение события `OnEpilog`.
2. Завершение буферизации страницы в `CMain::EndBufferContent()`. На этом этапе ядро добавляет HTML для распространения cookie между доменами и выполняет событие `OnEndBufferContent`.
3. Отправка ответа клиенту. Метод `Application::end()` вызывает `Response::send()` и переходит к завершению приложения через `Application::terminate()`.
4. Выполнение события `OnAfterEpilog`.
5. Запуск фоновых задач, в том числе проверки агентов `CAgent::CheckAgents` и отправки почтовых событий `\Bitrix\Main\Mail\EventManager::checkEvents`, если они включены в настройках. Ядро регистрирует эти задачи при инициализации приложения и выполняет их в `Application::terminate()`.
6. Завершение работы с кешем и закрытие соединений с базой данных.

Этапы «Подключить шапку» и «Подключить подвал» пропускаются при обработке запроса через AJAX-контроллер.

## Границы

- Покрывает: эпилог — `footer.php`, события `OnEpilog`, `OnEndBufferContent`, `OnAfterEpilog`, отправку ответа `Application::end()`, фоновые задачи.
- Не покрывает: начало запроса и служебную часть пролога.
- Смежное — `@docs/framework/request-lifecycle/prolog-before.md`, `@docs/framework/background-jobs/background-tasks.md`.

## Как выбрать

- Нужно изменить итоговый HTML — `OnEndBufferContent`.
- Нужно выполнить действие после ответа — `OnAfterEpilog` или фоновая задача.
- Долгая операция не должна задерживать пользователя — фоновая задача или агент.

## Параметры

- `OnEpilog` — событие перед завершением буферизации.
- `OnEndBufferContent` — событие с возможностью изменить итоговый HTML.
- `Application::end()` — отправка ответа и завершение приложения.
- `OnAfterEpilog` — событие после отправки ответа.
- `Application::terminate()` — выполнение фоновых задач и закрытие ресурсов.

## Пример

```php
EventManager::getInstance()->addEventHandler(
    'main',
    'OnEndBufferContent',
    static function (&$content): void
    {
        $content = str_replace('#WORK_AREA#', '', $content);
    },
);
```

## Антипаттерны

### ❌ Изменение HTML в `OnAfterEpilog`
**Почему плохо:** в этот момент ответ уже отправлен клиенту, поэтому изменения не попадут на страницу.
**Как надо:** изменять HTML в `OnEndBufferContent`, а другие правки ответа выполнять до `Application::end()`.

### ❌ Тяжелая синхронная работа в `OnEpilog`
**Почему плохо:** событие выполняется до отправки ответа, поэтому пользователь ждет завершения.
**Как надо:** выносить длительные операции в фоновые задачи или агентов.

## Чек-лист

- [ ] HTML изменяется в `OnEndBufferContent`, а не в `OnAfterEpilog`?
- [ ] Тяжелые операции не выполняются в `OnEpilog` синхронно?
- [ ] Заголовки устанавливаются до `Application::end()`?
- [ ] Учтено, что шапка и подвал пропускаются при AJAX-контроллере?
- [ ] Фоновые задачи ядро запускает в `Application::terminate()`?

## Связанные разделы

- @docs/framework/background-jobs/background-tasks.md — фоновые задачи.
- @docs/framework/background-jobs/agent-cron.md — запуск агентов в эпилоге.
- @docs/framework/request-lifecycle/prolog-before.md — начало жизненного цикла.
