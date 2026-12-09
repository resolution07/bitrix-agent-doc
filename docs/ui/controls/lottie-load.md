---
title: "Lottie: подключение и загрузка анимации"
description: "Расширение ui.lottie: загрузка Lottie-анимации методом BX.UI.Lottie.loadAnimation, параметры container, path, animationData, renderer, loop и autoplay."
ai_summary: "ui.lottie построено на библиотеке Lottie 5.13 и добавляет объект BX.UI.Lottie. loadAnimation() принимает container и один источник данных: path или animationData. renderer задает тип отрисовки, loop и autoplay управляют воспроизведением, name нужно для управления по имени."
tags: [bitrix, ui, lottie, animation, javascript]
---

# Lottie: подключение и загрузка анимации

## Описание

Lottie-анимации хранятся в формате JSON. Формат применяют для интерактивных элементов интерфейса: загрузочных экранов, индикаторов и других визуальных эффектов. Анимации не зависят от разрешения экрана и не нагружают сеть, в отличие от видео и растровых изображений.

В Bitrix Framework на базе библиотеки Lottie 5.13 доступно расширение `ui.lottie`. Оно позволяет подключать анимации в интерфейсе и управлять воспроизведением из JavaScript-кода. После подключения используйте объект `BX.UI.Lottie`.

## Границы

- Покрывает: расширение `ui.lottie`, метод `BX.UI.Lottie.loadAnimation()` и параметры `container`, `path`, `animationData`, `renderer`, `loop`, `autoplay`, `name`.
- Не покрывает: методы `AnimationItem`, события анимации, формат Lottie-файла.
- Смежное — `@docs/ui/controls/lottie-control.md`.

## Как выбрать

- Анимация лежит файлом — `path`; JSON уже загружен — `animationData`; одновременно нельзя.
- Нужна векторная графика — `renderer: 'svg'`; иначе `canvas` или `html`.

## Параметры

`BX.UI.Lottie.loadAnimation()` принимает объект:

- `container` — HTML-элемент, в который вставляется анимация. Обязательный параметр.
- `path` — путь к JSON-файлу с анимацией; файл должен быть доступен браузеру.
- `animationData` — данные анимации в виде загруженного JSON-объекта; альтернатива `path`.
- `renderer` — тип отрисовки: `svg`, `canvas` или `html`. Для векторной графики — `svg`.
- `loop` — зацикливание: `true` для бесконечного повтора или число циклов.
- `autoplay` — `true` запускает воспроизведение сразу после загрузки.
- `name` — имя экземпляра для управления через `BX.UI.Lottie.play(name)` и аналогичные методы.

Передавайте один источник данных: `path` или `animationData`.

## Пример

Подключение расширения:

```php
\Bitrix\Main\UI\Extension::load('ui.lottie');
```

```javascript
import {Lottie} from 'ui.lottie';
```

Загрузка анимации по URL:

```javascript
const animation = BX.UI.Lottie.loadAnimation({
    container: document.getElementById('lottie-container'),
    path: '/local/assets/animations/loader.json',
    renderer: 'svg',
    loop: true,
    autoplay: true
});

animation.addEventListener('data_failed', () => {
    console.error('Не удалось загрузить Lottie-анимацию');
});
```

Данные анимации из переменной:

```php
<?php
\Bitrix\Main\UI\Extension::load('ui.lottie');
?>

<div id="lottie-container" style="width: 120px; height: 120px;"></div>

<script>
BX.ready(() => {
    const container = document.getElementById('lottie-container');
    const animationData = {
        // JSON-объект Lottie-анимации
    };

    if (!container)
    {
        return;
    }

    const animation = BX.UI.Lottie.loadAnimation({
        container,
        animationData,
        renderer: 'svg',
        loop: true,
        autoplay: true,
    });

    animation.addEventListener('data_failed', () => {
        console.error('Не удалось обработать Lottie-анимацию');
    });
});
</script>
```

## Антипаттерны

### ❌ Вызов `loadAnimation()` до появления контейнера в DOM
```javascript
// ПЛОХО
const animation = BX.UI.Lottie.loadAnimation({
    container: document.getElementById('lottie-container'),
    path: '/local/loader.json',
});
```
**Почему плохо:** если элемента еще нет в DOM, анимация не отображается и ошибка неочевидна.
**Как надо:** дождаться готовности страницы (`BX.ready`) или создавать контейнер до вызова.

### ❌ Передача `path` и `animationData` одновременно
```javascript
// ПЛОХО
BX.UI.Lottie.loadAnimation({ container, path: '/loader.json', animationData: data });
```
**Почему плохо:** источники конфликтуют, поведение зависит от порядка обработки.
**Как надо:** выбирать один источник: файл по `path` либо готовый JSON в `animationData`.

## Чек-лист

- [ ] Передан только один источник: `path` или `animationData`?
- [ ] `loadAnimation()` вызывается после появления контейнера в DOM?
- [ ] Параметр `container` передан и является элементом?
- [ ] Ошибки загрузки обрабатываются событием `data_failed`?
- [ ] Параметр `name` задан, если нужно управлять анимацией по имени?

## Связанные разделы

- @docs/ui/controls/lottie-control.md — управление анимацией и события.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue 3 в Bitrix Framework.
