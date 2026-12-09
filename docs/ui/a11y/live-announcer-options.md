---
title: "Параметры LiveAnnouncerOptions"
description: "LiveAnnouncerOptions: politeness, container, baseDelay, charDelay, maxDelay и maxMessageLength; нормализация текста объявления."
ai_summary: "Конструктор LiveAnnouncer принимает politeness, container, baseDelay, charDelay, maxDelay и maxMessageLength. Задержка считается как baseDelay плюс длина сообщения на charDelay, но не больше maxDelay. Текст обрезается по maxMessageLength, пустые строки игнорируются, повтор последнего ожидающего сообщения не добавляется."
tags: [bitrix, ui, a11y, live-announcer, options, aria-live, javascript]
---

# Параметры LiveAnnouncerOptions

## Описание

Конструктор `LiveAnnouncer` принимает необязательный объект `LiveAnnouncerOptions`. Параметры задают контейнер live region, приоритет по умолчанию, задержки обработки очереди и предельную длину сообщения.

Передавайте в параметры задержек и длины положительные числа в миллисекундах. Если компоненту нужны нестандартные задержки, задавайте все связанные значения вместе: `baseDelay`, `charDelay` и `maxDelay`. Так проще предсказать, когда следующее сообщение попадет в live region.

## Границы

- Покрывает: `LiveAnnouncerOptions` — `politeness`, `container`, `baseDelay`, `charDelay`, `maxDelay`, `maxMessageLength`.
- Не покрывает: метод `announce()` и приоритеты, отдельный экземпляр и `destroy()`.
- Смежное — `@docs/ui/a11y/live-announcer.md`, `@docs/ui/a11y/live-announcer-instance.md`.

## Как выбрать

- Стандартные сообщения — оставить задержки по умолчанию.
- Нужны нестандартные задержки — задавать `baseDelay`, `charDelay` и `maxDelay` вместе.
- Длинные сообщения не нужны — уменьшить `maxMessageLength` и сократить текст.

## Параметры

```ts
type LiveAnnouncerOptions = {
    politeness?: AriaLivePoliteness;
    container?: HTMLElement;
    baseDelay?: number;
    charDelay?: number;
    maxDelay?: number;
    maxMessageLength?: number;
};

type AriaLivePoliteness = 'polite' | 'assertive';
```

#|
|| **Параметр** | **Тип** | **Описание** ||
|| `politeness` | `AriaLivePoliteness` | Задает приоритет по умолчанию. По умолчанию — `'polite'` ||
|| `container` | `HTMLElement` | Задает элемент, в который будет добавлена область объявления. По умолчанию — `document.body` или `document.documentElement` ||
|| `baseDelay` | `number` | Базовая задержка перед обработкой следующего сообщения в миллисекундах. По умолчанию — `500` ||
|| `charDelay` | `number` | Задержка за каждый символ сообщения в миллисекундах. По умолчанию — `30` ||
|| `maxDelay` | `number` | Максимальная задержка перед следующим сообщением в миллисекундах. По умолчанию — `4000` ||
|| `maxMessageLength` | `number` | Ограничивает длину сообщения. Более длинный текст обрезается и завершается многоточием. По умолчанию — `160` ||
|#

Итоговая задержка рассчитывается как `baseDelay + message.length * charDelay`, но не превышает `maxDelay`.

### Что происходит с сообщениями

`LiveAnnouncer` нормализует текст перед объявлением.

- Пустые строки и строки из пробельных символов игнорируются.
- Пробелы в начале и конце сообщения удаляются.
- Сообщение длиннее `maxMessageLength` обрезается и завершается многоточием.
- Повтор последнего ожидающего сообщения с тем же приоритетом не добавляется повторно.
- Сообщение с приоритетом `'assertive'` прерывает текущее объявление или ожидание и ставится в начало обработки.

Если после обработки сообщений список ожидания пуст, `LiveAnnouncer` очищает текст области объявления.

## Пример

```js
import { LiveAnnouncer } from 'ui.a11y';

const container = document.querySelector('#search-results');
if (!container)
{
    throw new Error('Search results container was not found.');
}

const announcer = new LiveAnnouncer({
    container,
    baseDelay: 300,
    charDelay: 20,
    maxDelay: 2500,
    maxMessageLength: 120,
});

announcer.announce('Результаты поиска обновлены.');
```

## Антипаттерны

### ❌ Очень маленькая задержка для длинных сообщений

```js
new LiveAnnouncer({
    baseDelay: 0,
    charDelay: 0,
    maxDelay: 0,
});
```
**Почему плохо:** несколько объявлений подряд попадают в live region почти одновременно, и скринридер читает только часть или перебивает сам себя.
**Как надо:** настраивать `baseDelay`, `charDelay` и `maxDelay` вместе под длину типичных сообщений.

### ❌ Длинный текст в объявлении

```js
announcer.announce(longErrorText);
```
**Почему плохо:** текст обрезается по `maxMessageLength` и теряет смысл.
**Как надо:** формулировать короткий результат действия и оставлять подробности в видимом интерфейсе.

## Чек-лист

- [ ] Задержки заданы положительными числами в миллисекундах?
- [ ] `maxMessageLength` соответствует длине типичных сообщений?
- [ ] Итоговая задержка не превышает `maxDelay`?
- [ ] Пустые строки и повторы не попадают в очередь?
- [ ] Приоритет `assertive` используется только для срочных сообщений?

## Связанные разделы

- @docs/ui/a11y/live-announcer.md — метод `announce()` и приоритеты.
- @docs/ui/a11y/live-announcer-instance.md — отдельный экземпляр и `destroy()`.
- @docs/ui/a11y/index.md — обзор расширения `ui.a11y`.
