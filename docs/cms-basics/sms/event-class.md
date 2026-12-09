---
title: "Класс Bitrix\\Main\\Sms\\Event"
description: "Отправка СМС через \\Bitrix\\Main\\Sms\\Event: конструктор, setSite, setLanguage, setTemplate, send, createMessageList и событие onBeforeSendSms."
ai_summary: "Класс \\Bitrix\\Main\\Sms\\Event ищет шаблон, подставляет данные и передает сообщение модулю messageservice. Конструктор принимает имя события и поля, setSite и setLanguage задают сайт и язык, setTemplate выбирает шаблон по ID, send(false) ставит в очередь. Событие main:onBeforeSendSms может отменить отправку."
tags: [bitrix, sms, sms-event, send, onbeforesendsms]
---

# Класс Bitrix\Main\Sms\Event

## Описание

Класс `\Bitrix\Main\Sms\Event` управляет отправкой СМС: ищет подходящий шаблон, подставляет данные и передает сообщение модулю Служба сообщений `messageservice`.

Конструктор `__construct(string $eventName, array $fields = [])` принимает имя СМС-события (совпадает с `EVENT_NAME` в шаблоне) и массив данных для подстановки.

Методы:

- `setSite($siteId)` — сайт для поиска шаблона; по умолчанию текущий;
- `setLanguage($languageId)` — язык для выбора шаблона; по умолчанию текущий;
- `setTemplate($templateId)` — конкретный шаблон по `ID`; поиск по событию и языку тогда не выполняется;
- `send($directly)` — отправка; `false` (по умолчанию) ставит сообщение в очередь, `true` отправляет сразу;
- `createMessageList()` — список сообщений на основе шаблонов, данные в поле `data`.

## Границы

- Покрывает: `\Bitrix\Main\Sms\Event`, конструктор, `setSite()`, `setLanguage()`, `setTemplate()`, `send()`, `createMessageList()` и событие `main:onBeforeSendSms`.
- Не покрывает: настройку провайдеров и `SmsManager`, создание СМС-шаблонов в интерфейсе.
- Смежное — `@docs/cms-basics/sms/messageservice.md`, `@docs/cms-basics/sms/overview.md`.

## Как выбрать

- Шаблон ищется по событию, сайту и языку — `setSite()` и `setLanguage()`.
- Нужен конкретный шаблон — `setTemplate($id)`, поиск по событию не выполняется.
- Сообщение срочное — `send(true)`, иначе очередь через `send(false)`.

## Параметры

Перед отправкой система вызывает событие `main:onBeforeSendSms`. Обработчик получает объект сообщения, может проверить данные или изменить текст. Если он вернет ошибку, сообщение не отправится.

```php
EventManager::getInstance()->addEventHandler(
    'main',
    'onBeforeSendSms',
    function(\Bitrix\Main\Event $event) {
        $msg = $event->getParameter('message');

        if (!preg_match('/^\+?[1-9]\d{7,14}$/', $msg->getTo()))
        {
            return new EventResult(EventResult::ERROR);
        }
    }
);
```

## Пример

```php
use Bitrix\Main\Sms\Event;

// Создаем событие с данными для подстановки в шаблон
$event = new Event('USER_CONFIRM_PHONE', [
    'CODE' => '123456',    // Подставится вместо #CODE# в шаблоне
    'USER_ID' => 42,       // Подставится вместо #USER_ID# в шаблоне
]);

// Настраиваем и отправляем сообщение
$result = $event
    ->setSite('s1')        // Указываем сайт для поиска шаблона
    ->setLanguage('ru')    // Указываем язык шаблона
    ->send(false) // false — отправка через очередь
;

// Проверяем результат отправки
if (!$result->isSuccess())
{
    foreach ($result->getErrorMessages() as $msg)
    {
        echo $msg;
    }
}
```

Отправка по конкретному шаблону:

```php
$result = (new Event('IGNORED_EVENT', $fields)) // Имя события игнорируется
    ->setSite('s1')
    ->setTemplate(105) // Используем шаблон с ID 105
    ->send() // Отправляем сообщение
;
```

## Антипаттерны

### ❌ Ожидание немедленной отправки при send(false)
**Почему плохо:** сообщение попадает в очередь и уходит после завершения текущего запроса. В отладке и срочных сценариях результат приходит с задержкой.
**Как надо:** для срочных сообщений передавать `send(true)`.

### ❌ setTemplate() вместе с расчетом на поиск по событию
**Почему плохо:** при указании шаблона по `ID` система не ищет его по событию и языку, поэтому смена имени события ничего не изменит.
**Как надо:** либо задавать шаблон явно и не менять событие, либо убрать `setTemplate()` и пользоваться поиском.

### ❌ Проверка только исключений вместо результата
**Почему плохо:** метод возвращает объект `\Bitrix\Main\Result`, ошибки лежат в `getErrorMessages()`. Без проверки `isSuccess()` ошибки отправки теряются.
**Как надо:** проверять `isSuccess()` и выводить или логировать сообщения об ошибках.

## Чек-лист

- [ ] Имя события в конструкторе совпадает с `EVENT_NAME` шаблона?
- [ ] `setSite()` и `setLanguage()` соответствуют сайту и языку активного шаблона?
- [ ] `setTemplate()` не используется одновременно с расчетом на поиск по событию?
- [ ] Для срочной отправки передается `send(true)`?
- [ ] Результат проверяется через `isSuccess()` и `getErrorMessages()`?

## Связанные разделы

- @docs/cms-basics/sms/messageservice.md — SmsManager и провайдеры.
- @docs/cms-basics/sms/overview.md — события и шаблоны СМС.
- @docs/cms-basics/mail/api.md — аналогичный API для писем.
