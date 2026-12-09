---
title: "Параметры слайдера main.sidepanel"
description: "Настройки open(url, options) в main.sidepanel: ширина, сторона появления, затемнение, загрузка через POST, кеширование, заголовок, история и кнопки действий."
ai_summary: "Слайдер принимает width, startPosition, animationDuration, overlayOpacity, requestMethod и requestParams, cacheable, title, allowChangeHistory, printable, newWindowLabel и copyLinkLabel. Данные доступны через slider.getData().get('key'). Кеширование включено по умолчанию."
tags: [bitrix, ui, sidepanel, parameters, javascript]
---

# Параметры слайдера main.sidepanel

## Описание

Параметр `options` в `open(url, options)` — объект настроек слайдера. Передавайте только те параметры, которые нужны конкретному сценарию: остальные значения компонент определяет сам.

Настройки делятся на три группы: размеры и отображение, загрузка содержимого, история и действия. Кеширование включено по умолчанию: закрытый слайдер сохраняется и переиспользуется при следующем открытии с тем же URL.

## Границы

- Покрывает: параметры `open(url, options)` — `width`, `startPosition`, `animationDuration`, `overlayOpacity`, `requestMethod`, `requestParams`, `cacheable`, `title`, `allowChangeHistory`, `printable`.
- Не покрывает: открытие панели, события и управление стеком.
- Смежное — `@docs/ui/main/sidepanel-open.md`; `@docs/ui/main/sidepanel-events-and-anchors.md`.

## Как выбрать

- Нужна POST-загрузка — передайте `requestMethod: 'post'` вместе с `requestParams`.
- Нужна панель снизу или сверху — задайте `startPosition`.
- Нужно свежее содержимое — оставляйте `cacheable: true` и сбрасывайте кеш через `destroy(url)`.

## Параметры

Размеры и отображение:

- `width` — ширина панели в пикселях; без значения ее рассчитывает компонент.
- `startPosition` — сторона появления: `right`, `bottom`, `top`. По умолчанию `right`.
- `animationDuration` — длительность анимации в миллисекундах. По умолчанию `200`.
- `overlayOpacity` — прозрачность затемнения от `0` до `100`. По умолчанию `40`.
- `overlayBgColor` — цвет затемнения в формате `#RRGGBB`. По умолчанию `#000000`.
- `hideControls` — скрывает стандартные элементы управления.

Загрузка содержимого:

- `contentCallback` — содержимое без загрузки iframe.
- `requestMethod` — `get` или `post`; `post` включает POST-запрос. По умолчанию `get`.
- `requestParams` — параметры POST-запроса.
- `allowCrossOrigin` — загрузка кросс-доменного iframe с обменом через `window.postMessage`.
- `loader` — индикатор загрузки: DOM-элемент или имя загрузчика.
- `skeleton` — имя скелетона на время загрузки.
- `cacheable` — сохранение слайдера после закрытия. По умолчанию `true`.

История и действия:

- `title` — заголовок слайдера.
- `autoFocus` — фокус в слайдер после открытия. По умолчанию `true`.
- `allowChangeHistory` — изменение URL через History API.
- `allowChangeTitle` — изменение `document.title`.
- `printable`, `newWindowLabel`, `newWindowUrl`, `copyLinkLabel` — кнопки печати, нового окна и копирования ссылки.
- `data` — пользовательские данные; читаются через `slider.getData().get('key')`.
- `events` — обработчики событий.

## Пример

POST-загрузка:

```js
BX.SidePanel.Instance.open('/reports/detail/', {
    width: 760,
    requestMethod: 'post',
    requestParams: {
        reportId: 42,
        mode: 'preview',
    },
});
```

Кнопки действий:

```js
BX.SidePanel.Instance.open('/company/policy/', {
    width: 800,
    printable: true,
    newWindowLabel: true,
    copyLinkLabel: true,
});
```

## Антипаттерны

### ❌ Чтение `data` как обычного объекта
```js
// ПЛОХО
const dealId = slider.getData().dealId;
```
**Почему плохо:** `getData()` возвращает объект `Dictionary`, а не исходный объект, поэтому свойство будет `undefined`.
**Как надо:** читать через `slider.getData().get('dealId')`.

### ❌ `requestParams` без `requestMethod: 'post'`
```js
// ПЛОХО
BX.SidePanel.Instance.open('/reports/', { requestParams: { id: 42 } });
```
**Почему плохо:** параметры POST игнорируются, потому что загрузка идет методом GET.
**Как надо:** передавать `requestMethod: 'post'` вместе с `requestParams`.

### ❌ Отключение кеша «на всякий случай»
```js
// ПЛОХО
BX.SidePanel.Instance.open('/tasks/1/', { cacheable: false });
```
**Почему плохо:** каждый показ заново загружает страницу, хотя данные не менялись, — лишние запросы и мигание.
**Как надо:** оставлять `cacheable: true` и сбрасывать кеш через `destroy(url)` после изменения данных.

## Чек-лист

- [ ] `requestParams` передан вместе с `requestMethod: 'post'`?
- [ ] Данные читаются через `slider.getData().get('key')`?
- [ ] `cacheable` не отключен без причины?
- [ ] `startPosition` соответствует сценарию?
- [ ] `width` задан, если ширина важна для содержимого?

## Связанные разделы

- @docs/ui/main/sidepanel-open.md — открытие панели.
- @docs/ui/main/sidepanel-events-and-anchors.md — события слайдера.
- @docs/ui/main/sidepanel-manage.md — управление панелями.
- @docs/ui/system/skeleton.md — скелетон на время загрузки.
