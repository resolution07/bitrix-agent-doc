---
title: "Динамические зоны композитного сайта"
description: "Динамические зоны композита: createFrame, startDynamicWithID, FrameBuffered, заглушки, борьба с мерцанием, события JavaScript и frameCacheVars."
ai_summary: "Динамическую зону в компоненте создает createFrame()->begin()/end(), вне компонента — startDynamicWithID/finishDynamicWithID или FrameBuffered. Мерцание убирают нейтральной заглушкой или localStorage. События onFrameDataProcessed и onBeforeDynamicBlockUpdate позволяют переинициализировать обработчики."
tags: [bitrix, performance, composite, dynamic-areas, javascript, frame]
---

# Динамические зоны композитного сайта

## Описание

Динамическая зона — участок страницы, который не попадает в статический кеш и обновляется отдельным AJAX-запросом. В шаблонах компонентов зону создает метод `$this->createFrame()`, который возвращает объект с методами `begin()` и `end()`. Для плавного появления контента используйте `setAnimation`, а динамичные части не вкладывайте друг в друга.

Если нужно создать зону вне компонента, например в `header.php`, используйте методы `startDynamicWithID` и `finishDynamicWithID`. Буферизация позволяет управлять заглушками и разделять логику основного контента и заглушки.

## Границы

- Покрывает: `createFrame()`, `startDynamicWithID()`/`finishDynamicWithID()`, `FrameBuffered`, заглушки, `localStorage` и события `onFrame*`.
- Не покрывает: включение композита и настройку режимов перезаписи кеша.
- Смежное — `@docs/performance/composite/overview.md`, `@docs/performance/composite/adaptation-and-reset.md`.

## Как выбрать

- Если зона внутри шаблона компонента — `$this->createFrame()->begin()` и `end()`.
- Если зона вне компонента — `startDynamicWithID()` или `FrameBuffered`.
- Если нужна отдельная заглушка — `FrameBuffered` с `beginStub()`.

## Параметры

- `createFrame($id)` — создает динамическую зону с идентификатором.
- `setAnimation(true)` — включает плавное появление контента.
- `startDynamicWithID($id)` / `finishDynamicWithID($id, $stub)` — открывают и закрывают зону вне компонента.
- `FrameBuffered($id)` — буферизированная зона с методами `begin()`, `beginStub()`, `end()`.
- `setAutoUpdate(false)` — отключает автоматическое обновление зоны.
- `setAutoUpdateTTL($seconds)` — задает время жизни кеша зоны.
- `setBrowserStorage(true)` — включает хранение данных зоны в локальном хранилище браузера.

## Пример

Зона вне компонента:

```php
\Bitrix\Main\Page\Frame::getInstance()->startDynamicWithID("area"); // Начало динамической зоны

// Здесь размещается динамический контент вне компонента

\Bitrix\Main\Page\Frame::getInstance()->finishDynamicWithID("area", ""); // Завершение динамической зоны
```

Буферизированная зона с заглушкой:

```php
$frame = new \Bitrix\Main\Page\FrameBuffered("my_dynamic_area"); // Создание буферизированной зоны

$frame->begin(); // Начало динамической зоны
   // Здесь размещается динамический контент

$frame->beginStub(); // Начало заглушки
   // Здесь размещается контент заглушки

$frame->end(); // Завершение динамической зоны
```

## Как избежать мерцания

Эффект мерцания возникает, когда пользователь видит заглушку перед загрузкой актуальных данных. Например, счетчик товаров в корзине сначала показывает `0`, а затем обновляется: в кеш записывается заглушка, пользователь видит страницу с ней и продолжает видеть ее даже при быстром AJAX-запросе.

Возможные решения:

1. **Настроить заглушку.** Показывайте нейтральный текст «Загрузка…» вместо значения `0 товаров`, которое пользователь может принять за актуальные данные.
2. **Использовать `localStorage`.** Сохраненное значение можно показать до ответа сервера, а затем заменить актуальным. Учитывайте, что данные в хранилище могут устареть.

```javascript
BX.localStorage.set("cart_count", 5); // Сохранение данных
var count = BX.localStorage.get("cart_count"); // Получение данных

/*
События localStorage:
 onLocalStorageSet — при сохранении данных.
onLocalStorageRemove — при удалении данных.
onLocalStorageChange — при изменении данных.
*/
```

## События JavaScript

Для подписки на события передайте в `BX.addCustomEvent` имя события и функцию-обработчик:

- `onFrameDataReceivedBefore` — перед началом цикла вставки динамических блоков;
- `onBeforeDynamicBlockUpdate` — перед вставкой каждого блока; вставка не происходит, если для зоны указано `$frame->setAutoUpdate(false)`;
- `onFrameDataReceived` — после передачи полученных данных на обработку;
- `onFrameDataProcessed` — после вставки динамических блоков, для инициализации обработчиков, которым нужен обновленный DOM.

```javascript
BX.addCustomEvent("onFrameDataProcessed", function(blocks, fromCache) {
    console.log("Динамические блоки вставлены", blocks, fromCache);
});
```

Глобальная переменная `window.frameCacheVars` содержит настройки композитного режима, а `window.frameRequestStart` помогает определить момент начала запроса данных. Наличие `frameCacheVars` не означает, что блоки уже вставлены в DOM.

## Антипаттерны

### ❌ Вложенные динамические зоны
**Почему плохо:** композитный JavaScript вставляет блоки по границам зон, и вложенность ломает разметку и порядок обновления.
**Как надо:** держать динамические зоны плоскими и не вкладывать одну в другую.

### ❌ Инициализация обработчиков только по `BX.ready`
**Почему плохо:** при повторном запросе часть DOM заменяется, и события, привязанные к динамическим зонам, теряются.
**Как надо:** переинициализировать обработчики в `onFrameDataProcessed`.

## Чек-лист

- [ ] Динамические зоны не вложены одна в другую?
- [ ] Заглушка не выглядит как реальное значение данных?
- [ ] Обработчики, зависящие от DOM, переинициализируются в `onFrameDataProcessed`?
- [ ] Идентификаторы динамических зон уникальны на странице?
- [ ] Вне компонента используются `startDynamicWithID()` и `finishDynamicWithID()` с одним ID?

## Связанные разделы

- @docs/performance/composite/overview.md — принцип работы композита.
- @docs/performance/composite/debugging.md — диагностика динамических зон.
- @docs/performance/composite/adaptation-and-reset.md — адаптация переменных и сброс кеша.
