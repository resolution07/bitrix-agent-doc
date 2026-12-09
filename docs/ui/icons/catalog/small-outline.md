---
title: "Каталог малых контурных иконок SmallOutline"
description: "Полный список иконок SmallOutline: коммуникации, уведомления, статусы и каналы, значения набора и CSS-классы ui.icon-set.small-outline."
ai_summary: "SmallOutline — малые контурные иконки для коммуникаций, уведомлений, статусов и каналов. Подключается расширением ui.icon-set.small-outline, значения имеют префикс SmallOutline и совпадают с CSS-классом без --."
tags: [bitrix, ui, icons, small-outline, reference]
---

# Каталог малых контурных иконок SmallOutline

## Описание

`SmallOutline` — малые контурные иконки: коммуникации, уведомления, статусы, каналы и вложения. Набор подключают CSS-расширением `ui.icon-set.small-outline`.

Значение из объекта совпадает с CSS-классом без начального `--`: `SmallOutline.CHECK` соответствует `so-check`. Набор используют в плотных элементах: чипах, метках, строках списков и подписях.

## Границы

- Покрывает: таблицу малых контурных иконок `SmallOutline` — значения объекта и CSS-классы расширения `ui.icon-set.small-outline`.
- Не покрывает: подключение библиотеки, обычный `Outline` и остальные наборы, их каталоги.
- Смежное — `@docs/ui/icons/connection.md`, `@docs/ui/icons/icon-sets.md`, `@docs/ui/icons/js-icon.md`.

## Параметры

Таблица содержит значение из объекта `SmallOutline` и соответствующий CSS-класс.


#|
|| **Значение** | **CSS-класс** ||
|| SmallOutline.AUDIO_TO_SCRIPT | so-audio-to-script ||
|| SmallOutline.CHECK | so-check ||
|| SmallOutline.CIRCLE_CHECK | so-circle-check ||
|| SmallOutline.CLOCK | so-clock ||
|| SmallOutline.CLOUD_TIME | so-cloud-time ||
|| SmallOutline.CROSS | so-cross ||
|| SmallOutline.DIGITS_24 | so-digits-24 ||
|| SmallOutline.DOUBLE_CHECK | so-double-check ||
|| SmallOutline.EARTH | so-earth ||
|| SmallOutline.GIFT | so-gift ||
|| SmallOutline.GLOBE_EXTRANET | so-globe-extranet ||
|| SmallOutline.GROUPME | so-groupme ||
|| SmallOutline.KIK | so-kik ||
|| SmallOutline.MAIL | so-mail ||
|| SmallOutline.MENTION | so-mention ||
|| SmallOutline.MESSAGE_2 | so-message-2 ||
|| SmallOutline.MESSAGE | so-message ||
|| SmallOutline.NOTIFICATION_OFF | so-notification-off ||
|| SmallOutline.NOTIFICATION | so-notification ||
|| SmallOutline.OPEN_CHANNELS | so-open-channels ||
|| SmallOutline.PERSON | so-person ||
|| SmallOutline.PIN | so-pin ||
|| SmallOutline.ROBOT | so-robot ||
|| SmallOutline.SLACK | so-slack ||
|| SmallOutline.SMALL_CROWN | so-small-crown ||
|| SmallOutline.SMALL_HEART | so-small-heart ||
|| SmallOutline.SMALL_PHONE_UP | so-small-phone-up ||
|| SmallOutline.SOUND_OFF | so-sound-off ||
|| SmallOutline.STOP | so-stop ||
|| SmallOutline.TELEGRAM | so-telegram ||
|| SmallOutline.TIMER_DOT | so-timer-dot ||
|| SmallOutline.TRANSCRIPTION | so-transcription ||
|| SmallOutline.TWILLIO | so-twillio ||
|| SmallOutline.UNDO | so-undo ||
|| SmallOutline.UNPIN | so-unpin ||
|| SmallOutline.VACATION | so-vacation ||
|| SmallOutline.VK | so-vk ||
|| SmallOutline.WINDOW_SCREEN | so-window-screen ||
|#

## Пример

```js
import { Icon, SmallOutline } from 'ui.icon-set.api.core';
import 'ui.icon-set.small-outline';

const icon = new Icon({
    icon: SmallOutline.CHECK,
    size: 24,
});

document.getElementById('icon-container').append(icon.render());
```

## Чек-лист

- [ ] Значение взято из объекта `SmallOutline`, а не из строки?
- [ ] Подключено расширение `ui.icon-set.small-outline`?
- [ ] Набор использован в плотном элементе: чипе, метке или строке списка?
- [ ] CSS-класс указан без префикса `--`?

## Связанные разделы

- @docs/ui/icons/connection.md — подключение библиотеки иконок.
- @docs/ui/icons/icon-sets.md — наборы и их CSS-расширения.
- @docs/ui/icons/js-icon.md — создание иконки классом `Icon`.
- @docs/ui/icons/html.md — вывод иконки через CSS-классы.
