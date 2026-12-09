---
title: "События уведомлений: action, click и close"
description: "События ui.notification-manager через Notifier.subscribe: action с button_1, button_2 и userInput, click и причина закрытия closed_by_user или expired."
ai_summary: "Notifier.subscribe(eventName, handler) подписывает на события уведомлений; неподдерживаемое имя вызывает ошибку. action отдает id, action и userInput, click — id, close — id и reason. Для быстрого ответа проверяют userInput, а не код действия."
tags: [bitrix, ui, notification, javascript, events]
---

# События уведомлений: action, click и close

## Описание

Метод `Notifier.subscribe(eventName, handler)` подписывает обработчик на события уведомлений. Если передать неподдерживаемое имя события, метод вызовет ошибку.

Событие `action` вызывается при клике по кнопке или отправке быстрого ответа. В `event.getData()` передаются `id` — идентификатор уведомления, `action` — код действия и `userInput` — текст быстрого ответа, если пользователь его отправил.

Для кнопок событие `action` возвращает код `button_1` или `button_2`. Для быстрого ответа обработчик получает текст в `userInput`, а код действия зависит от того, где показано уведомление. Поэтому проверяйте наличие `userInput`, а не значение `action`.

Событие `close` возвращает причину `closed_by_user`, если пользователь закрыл уведомление, или `expired`, если оно закрылось автоматически.

## Границы

- Покрывает: `Notifier.subscribe(eventName, handler)`, события `action`, `click`, `close`, поля `id`, `action`, `userInput` и `reason`.
- Не покрывает: показ уведомлений и серверную отправку.
- Смежное — `@docs/ui/notifications/notification-manager.md`; `@docs/ui/notifications/notification-manager-server.md`.

## Как выбрать

- Пользователь нажал кнопку или отправил быстрый ответ — обрабатывайте событие `action`.
- Нужно узнать причину закрытия — подпишитесь на `close` и проверьте `reason`.

## Параметры

- `action` — данные: `id`, `action`, `userInput`.
- `click` — данные: `id`.
- `close` — данные: `id`, `reason` (`closed_by_user` или `expired`).

Подписка выполняется один раз на странице: обработчик получает события всех уведомлений, поэтому фильтруйте их по `id`. Идентификатор задается при показе уведомления и приходит в данные каждого события, что позволяет связать реакцию пользователя с конкретным сообщением.

События не заменяют серверную проверку: если действие меняет данные, отправляйте запрос в контроллер и проверяйте права там, а событие используйте только как точку входа.

## Пример

```js
import { Notifier } from 'ui.notification-manager';

Notifier.subscribe('action', (event) => {
    const { id, action, userInput } = event.getData();

    if (userInput)
    {
        console.log(`Ответ для уведомления ${id}: ${userInput}`);
        return;
    }

    console.log(`Выбрано действие ${action} для уведомления ${id}`);
});

Notifier.notifyViaBrowserProvider({
    id: 'document-approval',
    title: 'Документ ожидает решения',
    button1Text: 'Согласовать',
    button2Text: 'Отклонить',
});
```

```js
import { Notifier } from 'ui.notification-manager';

Notifier.subscribe('click', (event) => {
    const { id } = event.getData();

    console.log(`Пользователь нажал на уведомление ${id}`);
});
```

```js
import { Notifier } from 'ui.notification-manager';

Notifier.subscribe('close', (event) => {
    const { id, reason } = event.getData();

    console.log(`Уведомление ${id} закрыто: ${reason}`);
});
```

## Антипаттерны

### ❌ Разбор быстрого ответа по коду `action`
```js
// ПЛОХО
if (action === 'reply')
{
    handleReply(userInput);
}
```
**Почему плохо:** код действия для быстрого ответа зависит от окружения, поэтому условие может не выполниться.
**Как надо:** проверять `userInput`: если он непустой, это ответ пользователя.

### ❌ Подписка на каждое уведомление
```js
// ПЛОХО
showNotification(); Notifier.subscribe('action', handler);
```
**Почему плохо:** обработчики накапливаются, и одно действие вызовет несколько реакций.
**Как надо:** подписываться один раз при инициализации страницы и фильтровать события по `id`.

## Чек-лист

- [ ] Подписка выполнена один раз при инициализации страницы?
- [ ] Быстрый ответ определяется по `userInput`, а не по `action`?
- [ ] События фильтруются по `id`?
- [ ] Действие с изменением данных проверяет права на сервере?
- [ ] `reason` сравнивается с `closed_by_user` или `expired`?

## Связанные разделы

- @docs/ui/notifications/notification-manager.md — показ уведомлений.
- @docs/ui/notifications/notification-manager-server.md — серверная отправка.
