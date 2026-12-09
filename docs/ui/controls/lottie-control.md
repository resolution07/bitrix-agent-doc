---
title: "Lottie: управление анимацией и события"
description: "Методы AnimationItem для Lottie-анимации: play, stop, pause, setSpeed, setDirection, goToAndStop, destroy, а также события complete, loopComplete и data_failed."
ai_summary: "loadAnimation() возвращает AnimationItem. Методы play, stop, pause, togglePause, setSpeed, setDirection и goToAndStop управляют воспроизведением. События complete, loopComplete, enterFrame и data_failed подписываются через addEventListener. destroy() удаляет анимацию и освобождает память."
tags: [bitrix, ui, lottie, animation, javascript, events]
---

# Lottie: управление анимацией и события

## Описание

Метод `loadAnimation` возвращает объект `AnimationItem`. Используйте методы объекта, чтобы управлять анимацией программно: останавливать, ускорять, переводить к нужному кадру.

Когда анимация больше не нужна, удалите ее из DOM и остановите внутренние таймеры методом `destroy()`. Это важно при смене страницы или перерисовке блока, иначе таймеры продолжают работать.

## Границы

- Покрывает: объект `AnimationItem` — `play()`, `stop()`, `pause()`, `setSpeed()`, `setDirection()`, `goToAndStop()`, `destroy()` и события.
- Не покрывает: подключение расширения `ui.lottie` и параметры `loadAnimation()`.
- Смежное — `@docs/ui/controls/lottie-load.md`.

## Как выбрать

- Нужен код после каждого цикла — `loopComplete`; после всей анимации — `complete`.
- Зацикливание числом циклов — `complete` наступит после последнего цикла.

## Параметры

Методы `AnimationItem`:

- `play()` — запускает воспроизведение.
- `stop()` — останавливает воспроизведение и возвращает к первому кадру.
- `pause()` — приостанавливает на текущем кадре.
- `togglePause()` — переключает паузу.
- `setSpeed(speed)` — скорость: `1` — нормальная, `0.5` — вдвое медленнее, `2` — вдвое быстрее.
- `setDirection(direction)` — направление: `1` — обычное, `-1` — обратное.
- `goToAndStop(value, isFrame)` — переходит к времени или кадру и останавливается.
- `goToAndPlay(value, isFrame)` — переходит к времени или кадру и продолжает воспроизведение.
- `destroy()` — полностью уничтожает экземпляр.

События подписываются через `addEventListener`:

- `complete` — анимация завершена.
- `loopComplete` — завершен очередной цикл при `loop: true`.
- `enterFrame` — событие на каждый кадр.
- `drawnFrame` — кадр отрендерен и отображен.
- `segmentStart` — смена сегмента анимации.
- `config_ready` — конфигурация загружена.
- `data_ready` — JSON загружен и обработан.
- `DOMLoaded` — анимация добавлена в DOM.
- `destroy` — анимация удалена.
- `data_failed` — ошибка загрузки или обработки данных.
- `loaded_images` — все внешние изображения загружены.

## Пример

```javascript
animation.setSpeed(0.5);
animation.setDirection(1);
animation.play();

animation.addEventListener('complete', () => {
    console.log('Анимация завершена');
});

animation.addEventListener('loopComplete', () => {
    console.log('Завершен один цикл');
});
```

Освобождение памяти при смене страницы:

```javascript
// Полностью уничтожить экземпляр, например, при смене страницы
animation.destroy();
```

## Антипаттерны

### ❌ Удаление контейнера без `destroy()`
```javascript
// ПЛОХО
container.innerHTML = '';
```
**Почему плохо:** экземпляр `AnimationItem` продолжает держать таймеры и ссылки на DOM, что приводит к утечке памяти.
**Как надо:** перед удалением разметки вызывать `animation.destroy()`.

### ❌ Подписка на `complete` без учета `loop: true`
```javascript
// ПЛОХО
animation.addEventListener('complete', showResult);
```
**Почему плохо:** при зацикливании событие `complete` не наступает, и логика после анимации не выполняется.
**Как надо:** использовать `loopComplete` или передавать в `loop` число циклов.

### ❌ Изменение скорости до загрузки данных
```javascript
// ПЛОХО
BX.UI.Lottie.loadAnimation(options).setSpeed(2);
```
**Почему плохо:** настройки применяются к анимации, которая еще не обработала JSON, и могут быть сброшены.
**Как надо:** менять параметры в обработчике события `data_ready`.

## Чек-лист

- [ ] Перед удалением разметки вызывается `destroy()`?
- [ ] При `loop: true` подписка идет на `loopComplete`, а не на `complete`?
- [ ] Скорость и направление меняются после события `data_ready`?
- [ ] Обработчики снимаются вместе с экземпляром анимации?
- [ ] Переход к кадру выполняется через `goToAndStop()` или `goToAndPlay()`?

## Связанные разделы

- @docs/ui/controls/lottie-load.md — подключение расширения и загрузка анимации.
- @docs/ui/system/skeleton.md — скелетон-заглушка на время загрузки данных.
