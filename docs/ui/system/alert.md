---
title: "Системный алерт ui.system.alert"
description: "Компонент Alert расширения ui.system.alert: создание блока уведомления, параметры design, content, leftImage, hasCloseButton и варианты AlertDesign."
ai_summary: "ui.system.alert экспортирует класс Alert и объекты AlertDesign. Алерт создают с design и content, узел получают через render(). Оформление задают значения tinted, tintedSuccess, tintedWarning и tintedAlert. Содержимым может быть строка или готовый DOM-узел."
tags: [bitrix, ui, alert, javascript, system]
---

# Системный алерт ui.system.alert

## Описание

Системный алерт — блок для уведомлений, предупреждений и ошибок в интерфейсе. В него можно передать короткий текст или готовый DOM-узел. Компонент оформляет сообщение по правилам дизайн-системы: задает фон и рамку, может показать изображение слева и кнопку закрытия.

В Bitrix Framework за системный алерт отвечает расширение `ui.system.alert`. Оно экспортирует класс `BX.UI.System.Alert.Alert`, объект `AlertDesign` и Vue-компонент.

Чтобы создать алерт, создайте экземпляр `Alert`, передайте текст или DOM-узел в `content`, получите DOM-узел через `render()` и добавьте его на страницу.

## Границы

- Покрывает: `Alert` и `AlertDesign` — `content`, `design`, `leftImage`, `hasCloseButton`, `events.closeButtonClick` и значения `tinted`, `tintedSuccess`, `tintedWarning`, `tintedAlert`.
- Не покрывает: методы `render()` и `destroy()`, закрытие алерта и Vue-версию.
- Смежное — `@docs/ui/system/alert-control.md`; короткие уведомления — `@docs/ui/notifications/notification-manager.md`.

## Как выбрать

- Если сообщение информационное — `AlertDesign.tinted`.
- Если действие выполнено успешно — `AlertDesign.tintedSuccess`.
- Если это предупреждение — `AlertDesign.tintedWarning`, если ошибка — `AlertDesign.tintedAlert`.

## Параметры

- `design` — вариант оформления. По умолчанию `AlertDesign.tinted`.
- `hasCloseButton` — кнопка закрытия. Передайте `true`, чтобы показать кнопку.
- `leftImage` — URL изображения слева. По умолчанию `null`; пустая строка или `null` скрывают изображение.
- `content` — строка или DOM-узел. Если передан DOM-узел, компонент очистит контейнер `.ui-system-alert__content` и вставит узел внутрь; `null` очищает контейнер без вставки.
- `events.closeButtonClick` — обработчик клика по кнопке закрытия. По умолчанию `null`.

Значения `AlertDesign`:

- `AlertDesign.tinted` — синий нейтральный алерт для информационных сообщений.
- `AlertDesign.tintedSuccess` — зеленый алерт об успешном действии.
- `AlertDesign.tintedWarning` — желтый алерт для предупреждений.
- `AlertDesign.tintedAlert` — красный алерт для ошибок и критичных сообщений.

## Пример

```js
import { Alert, AlertDesign } from 'ui.system.alert';

const alert = new Alert({
    design: AlertDesign.tintedSuccess,
    content: 'Настройки сохранены.',
});

document.getElementById('alert-container').append(alert.render());
```

Содержимое в виде DOM-узла и изображение:

```js
import { Alert, AlertDesign } from 'ui.system.alert';

const content = document.createElement('div');
content.textContent = 'Проверьте обязательные поля.';

const alert = new Alert({
    design: AlertDesign.tintedWarning,
    content,
    leftImage: '/images/alert-illustration.svg',
});

document.getElementById('alert-container').append(alert.render());
```

Подключение из PHP:

```php
\Bitrix\Main\UI\Extension::load('ui.system.alert');
```

## Антипаттерны

### ❌ Вставка `render()` повторно
```js
// ПЛОХО
container.append(alert.render());
container.append(alert.render());
```
**Почему плохо:** повторный вызов возвращает тот же узел, поэтому он просто перемещается, а не добавляется второй алерт.
**Как надо:** вызывать `render()` один раз и сохранять узел; для второго алерта создавать новый экземпляр.

### ❌ Пользовательский текст через HTML-строку в `content`
```js
// ПЛОХО
new Alert({ content: `<b>${message}</b>` });
```
**Почему плохо:** строка вставляется как содержимое блока без учета источника, поэтому данные пользователя могут добавить разметку.
**Как надо:** передавать DOM-узел с текстом через `textContent`.

## Чек-лист

- [ ] Передается ли `design` константой из `AlertDesign`, а не строкой?
- [ ] Передается ли пользовательский текст DOM-узлом с `textContent`, а не HTML-строкой?
- [ ] Вызывается ли `render()` один раз на экземпляр?
- [ ] Загружено ли расширение `ui.system.alert` через `Extension::load()`?
- [ ] Задан ли `leftImage`, только если изображение действительно нужно?

## Связанные разделы

- @docs/ui/system/alert-control.md — закрытие, методы и Vue-компонент.
- @docs/ui/notifications/notification-manager.md — короткие уведомления вне сценария страницы.
- @docs/ui/system/label.md — компактный статус.
