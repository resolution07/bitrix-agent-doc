---
title: "Менеджер уведомлений ui.notification-manager"
description: "Показ уведомлений через Notifier.notify и notifyViaBrowserProvider из ui.notification-manager: параметры id, title, text, icon, кнопки и поле быстрого ответа."
ai_summary: "ui.notification-manager сам выбирает место показа: страница, браузер или десктопное приложение. Notifier.notify(options) показывает уведомление, notifyViaBrowserProvider() принудительно выводит его внутри страницы. id обязателен, пустая строка вызывает ошибку."
tags: [bitrix, ui, notification, javascript, notifications]
---

# Менеджер уведомлений ui.notification-manager

## Описание

Менеджер уведомлений — компонент для показа коротких сообщений вне основного сценария страницы: результата операции, нового события или действия, которое требует внимания.

Расширение `ui.notification-manager` само определяет, где показать уведомление: внутри страницы, в браузере или в десктопном приложении.

Для локального уведомления вызовите `Notifier.notify()` в JavaScript. Если сообщение нужно вывести именно внутри страницы, используйте `Notifier.notifyViaBrowserProvider()`. Уведомление внутри страницы закрывается автоматически через шесть секунд; пользователь также может закрыть его вручную. Если пользователь раскрыл поле быстрого ответа, автозакрытие отключается.

Чтобы отправить уведомление с сервера, создайте объект `Bitrix\UI\NotificationManager\Notification` и передайте его в `Bitrix\UI\NotificationManager\Notifier::notify()`.

## Границы

- Покрывает: расширение `ui.notification-manager`, `Notifier.notify()`, `Notifier.notifyViaBrowserProvider()`, параметры `id`, `title`, `text`, `icon`, кнопки и поле быстрого ответа.
- Не покрывает: события уведомлений и серверную отправку через Pull.
- Смежное — `@docs/ui/notifications/notification-manager-events.md`; `@docs/ui/notifications/notification-manager-server.md`.

## Как выбрать

- Сообщение должно появиться внутри страницы — вызывайте `Notifier.notifyViaBrowserProvider()`.
- Место показа не важно — достаточно `Notifier.notify()`.
- Нужен ввод ответа пользователя — задайте `inputPlaceholderText`.

## Параметры

- `id` — обязательный идентификатор уведомления; используется в событиях. Пустая строка вызывает ошибку.
- `category` — категория. По умолчанию пустая строка.
- `title` — заголовок. По умолчанию пустая строка.
- `text` — основной текст. По умолчанию пустая строка.
- `icon` — URL изображения. По умолчанию пустая строка.
- `inputPlaceholderText` — подсказка для поля быстрого ответа; без параметра поле не выводится.
- `button1Text`, `button2Text` — тексты кнопок действия; без параметра кнопка не выводится.

Если передать непустой `inputPlaceholderText`, уведомление покажет поле быстрого ответа, а `button1Text` и `button2Text` не используются. Если кнопки или поле должны появиться именно внутри страницы, используйте `Notifier.notifyViaBrowserProvider()`.

## Пример

```php
\Bitrix\Main\UI\Extension::load('ui.notification-manager');
```

```js
import { Notifier } from 'ui.notification-manager';

Notifier.notify({
    id: 'task-deadline-update-error',
    text: 'Не удалось сохранить срок задачи.',
});
```

```js
import { Notifier } from 'ui.notification-manager';

Notifier.notifyViaBrowserProvider({
    id: 'booking-save-error',
    title: 'Бронирование не сохранено',
    text: 'Проверьте обязательные поля.',
});
```

## Антипаттерны

### ❌ Уведомление без `id`
```js
// ПЛОХО
Notifier.notify({ text: 'Готово' });
```
**Почему плохо:** `id` обязателен: пустая строка вызывает ошибку, а без идентификатора нельзя сопоставить события `action`, `click` и `close`.
**Как надо:** задавать стабильный `id`, например `report-ready`.

### ❌ `Notifier.notify()` ради сообщения внутри страницы
```js
// ПЛОХО
Notifier.notify({ id: 'save-error', button1Text: 'Повторить' });
```
**Почему плохо:** менеджер сам выбирает окружение, поэтому кнопка может оказаться в системном уведомлении браузера, где сценарий страницы недоступен.
**Как надо:** использовать `Notifier.notifyViaBrowserProvider()`, если кнопки и поле ответа должны быть частью страницы.

## Чек-лист

- [ ] У уведомления задан непустой `id`?
- [ ] Для кнопок и поля ответа внутри страницы выбран `notifyViaBrowserProvider()`?
- [ ] `inputPlaceholderText` и `button1Text` не переданы одновременно?
- [ ] Расширение загружено через `Extension::load('ui.notification-manager')`?
- [ ] `id` стабилен, чтобы связать события `action`, `click`, `close`?

## Связанные разделы

- @docs/ui/notifications/notification-manager-events.md — события `action`, `click`, `close`.
- @docs/ui/notifications/notification-manager-server.md — отправка с сервера через Pull.
- @docs/ui/system/alert.md — встроенный блок уведомления.
