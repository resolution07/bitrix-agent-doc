---
title: "Модуль Служба сообщений и SmsManager"
description: "Настройка модуля messageservice, класс SmsManager: провайдеры, отправка сообщений, статусы, нормализация номеров и событие OnMessageSuccessfullySent."
ai_summary: "Модуль messageservice управляет подключением СМС-провайдеров. SmsManager предоставляет getSenders, getDefaultSender, getUsableSender, getSenderById, sendMessage, createMessage, sendMessageDirectly и createMessageListByTemplate. Номера нормализуются к международному формату, результат приходит объектом Result, а OnMessageSuccessfullySent подтверждает только постановку в очередь."
tags: [bitrix, sms, messageservice, smsmanager, providers]
---

# Модуль Служба сообщений и SmsManager

## Описание

Чтобы отправить СМС, система использует внешних провайдеров. Модуль Служба сообщений `messageservice` управляет подключением к провайдерам и настройками отправки. Модуль устанавливают на странице *Настройки > Настройки продукта > Модули*.

Настройки модуля: *Сколько дней хранить сообщения*, *Сколько сообщений отправлять за один хит*, *Службы отправки SMS*, *Дневные лимиты отправки SMS*.

Класс `\Bitrix\MessageService\Sender\SmsManager` дает единый интерфейс для работы с провайдерами. Каждый провайдер — класс в пространстве `\Bitrix\MessageService\Sender\Sms\` с константой `ID`, например `SmsRu::ID` или `Ednaru::ID`. Полный список дает `getSenders()`: система включает только провайдеры, поддерживаемые текущей конфигурацией.

Перед использованием методов подключите модуль: `\Bitrix\Main\Loader::includeModule('messageservice');`.

## Границы

- Покрывает: модуль `messageservice`, `SmsManager`, провайдеров `Sms\`, `createMessage()`, `send()`, `sendDirectly()`, `getMessageStatus()`, событие `OnMessageSuccessfullySent`.
- Не покрывает: класс `\Bitrix\Main\Sms\Event` и шаблоны СМС-событий.
- Смежное — `@docs/cms-basics/sms/event-class.md`, `@docs/cms-basics/sms/overview.md`.

## Как выбрать

- Нужна расширенная настройка и привязка к модулю — `createMessage()` с `MESSAGE_HEADERS`.
- Нужна простая отправка через провайдера — `sendMessage($fields)`.
- Нужна отправка без очереди — `sendDirectly()`, не вместе с `send()`.

## Пример

Отправка с расширенной настройкой:

```php
$message = \Bitrix\MessageService\Sender\SmsManager::createMessage([
    'SENDER_ID' => \Bitrix\MessageService\Sender\Sms\Ednaru::ID,
    'MESSAGE_TO' => $phoneNumber,
    'MESSAGE_FROM' => $channelId,
    'MESSAGE_BODY' => $text,
    'MESSAGE_HEADERS' => [
        'module_id' => 'crm', // Привязка к модулю, например, CRM
        'bindings' => [ // Связи с CRM-объектами
            [
                'OWNER_TYPE_ID' => 1, // Тип объекта, например, лид
                'OWNER_ID' => 57, // Идентификатор объекта
            ],
        ],
    ],
]);

// Отправить через очередь
$result = $message->send();
```

Чтобы отправить без очереди, замените `send()` на `sendDirectly()`. Не вызывайте оба метода для одного сообщения.

## Параметры

- `getSenders()`, `getDefaultSender()`, `getUsableSender()`, `getSenderById($id)` — работа с провайдерами.
- `sendMessage($fields)` — отправка через указанного провайдера, сообщение добавляется в очередь.
- `createMessage($fields)` — расширенная настройка: `MESSAGE_HEADERS`, выбор момента отправки.
- `sendMessageDirectly($fields)` — немедленная отправка.
- `createMessageListByTemplate($eventName, $data)` — список сообщений по шаблонам.
- `getMessageStatus($messageId)` — статус у провайдера, который его поддерживает.

Событие `OnMessageSuccessfullySent` возникает, когда `sendMessage()` успешно добавил сообщение в очередь. Оно не подтверждает доставку СМС.

## Антипаттерны

### ❌ Вызов send() и sendDirectly() для одного сообщения
**Почему плохо:** сообщение уйдет дважды — из очереди и напрямую.
**Как надо:** выбирать один способ отправки.

### ❌ Трактовка OnMessageSuccessfullySent как подтверждения доставки
**Почему плохо:** событие срабатывает при постановке в очередь, а не при получении СМС абонентом. Логика, которая на него опирается, считает недоставленные сообщения доставленными.
**Как надо:** для подтверждения использовать `getMessageStatus()` у провайдера, поддерживающего статусы.

### ❌ Обращение к getMessageStatus() без обработки ошибок ядра
**Почему плохо:** при несуществующем ID сообщения или провайдере без поддержки статусов метод выбрасывает PHP-ошибку из-за обращения к отсутствующему классу, и ветка `else` не выполняется.
**Как надо:** проверять поддержку статусов и существование сообщения до вызова, а вызов оборачивать в обработку исключений.

## Чек-лист

- [ ] Модуль подключен через `Loader::includeModule('messageservice')`?
- [ ] Для одного сообщения вызван только один метод: `send()` или `sendDirectly()`?
- [ ] `OnMessageSuccessfullySent` не трактуется как подтверждение доставки?
- [ ] Статус проверяется через `getMessageStatus()` у провайдера с поддержкой статусов?
- [ ] Вызов `getMessageStatus()` обернут в обработку исключений?

## Связанные разделы

- @docs/cms-basics/sms/event-class.md — отправка по шаблонам события.
- @docs/cms-basics/sms/overview.md — порядок отправки СМС.
- @docs/cms-basics/users/api.md — данные пользователя для подстановки.
