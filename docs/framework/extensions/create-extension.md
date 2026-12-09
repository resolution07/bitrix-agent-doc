---
title: "Создание и сборка расширения"
description: "Пошаговое создание расширения my.message: установка @bitrix/cli, файлы src, bundle.config.js, сборка bitrix build и подключение через Extension::load."
ai_summary: "Установите @bitrix/cli, создайте /local/js/my/message/ с src и dist, добавьте точку входа и bundle.config.js с namespace, соберите bitrix build и подключите Extension::load('my.message') на странице."
tags: [bitrix, extensions, bitrix-cli, build, javascript]
---

# Создание и сборка расширения

## Описание

Создадим расширение `my.message`, которое выводит сообщение на странице. Файлы разместим в `/local/js/my/message/`, экспортируемую функцию — в `BX.My.Message`.

Для работы сборщика нужны Node.js и npm. Установите `@bitrix/cli` через npm: `npm install -g @bitrix/cli`. После установки команда `bitrix` доступна в терминале.

В корне сайта создайте папку `/local/js/my/message/` с подпапками `src` и `dist`. Добавьте файл `src/message.js` с функцией `showMessage()`. Импорт `main.core` добавляет зависимость на JS-ядро, нужное для `BX.ready`. Импорт CSS включает стили в сборку.

В файле `bundle.config.js` задайте точку входа, пути к бандлам и пространство имен для экспортов. Имя расширения `my.message` определяется путем `/local/js/my/message/` и используется при подключении через PHP. Параметр `namespace` задает имя объекта JavaScript: функция `showMessage` будет доступна как `BX.My.Message.showMessage`.

Перейдите в папку расширения и запустите сборку командой `bitrix build`. Сборщик создаст файлы `dist/message.bundle.js` и `dist/message.bundle.css`. При включенном по умолчанию параметре `adjustConfigPhp` он также создаст или обновит `config.php`, добавив пути к бандлам и зависимость `main.core`.

После изменения исходных файлов повторно выполните `bitrix build`. Для автоматической пересборки используйте `bitrix build --watch`.

## Границы

- Покрывает: установку `@bitrix/cli`, структуру `/local/js/my/message/`, `bundle.config.js`, сборку `bitrix build` и подключение через `Extension::load()`.
- Не покрывает: полный набор параметров `config.php` и необязательные директории расширения.
- Смежное — `@docs/framework/extensions/extension-config.md`, `@docs/framework/extensions/extension-usage.md`.

## Как выбрать

- Правки вносятся постоянно — держите включенной сборку `bitrix build --watch`.
- Расширение переносят на другой сайт — копируйте папку целиком с `config.php` и `dist`.
- Функционал нужен не сразу — подключайте через `Runtime.loadExtension()`.

## Параметры

- `npm install -g @bitrix/cli` — установка сборщика.
- `bitrix build` — однократная сборка.
- `bitrix build --watch` — пересборка при изменениях.
- `Extension::load('my.message')` — подключение на странице.

## Пример

```javascript
import 'main.core';
import './message.css';

export function showMessage(container)
{
    container.textContent = 'Расширение подключено';
    container.classList.add('my-message');
}
```

```javascript
module.exports = {
    input: './src/message.js',
    output: {
        js: './dist/message.bundle.js',
        css: './dist/message.bundle.css',
    },
    namespace: 'BX.My.Message',
};
```

```php
<?php

use Bitrix\Main\UI\Extension;

require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/header.php';

Extension::load('my.message');
?>
<div id="extension-message"></div>
<script>
    BX.ready(function () {
        BX.My.Message.showMessage(document.getElementById('extension-message'));
    });
</script>
<?php
require $_SERVER['DOCUMENT_ROOT'] . '/bitrix/footer.php';
```

## Антипаттерны

### ❌ Перенос расширения без `config.php` и `dist`
**Почему плохо:** на другом сайте расширение не подключится: не будет ни описания файлов, ни собранных бандлов.
**Как надо:** копировать папку расширения целиком вместе с `config.php` и собранными файлами `dist`.

### ❌ Отсутствие пересборки после правки `src`
**Почему плохо:** браузер получает старый бандл из `dist`, и изменения не видны.
**Как надо:** запускать `bitrix build` или держать включенным режим `--watch`.

## Чек-лист

- [ ] Исходники лежат в `src`, а бандлы собираются в `dist` без ручных правок?
- [ ] В `bundle.config.js` заданы `input`, `output` и `namespace`?
- [ ] После правки `src` выполнена пересборка `bitrix build`?
- [ ] Расширение подключено через `Extension::load()`, а не тегом `<script>`?
- [ ] Папка расширения переносится вместе с `config.php` и `dist`?

## Связанные разделы

- @docs/framework/extensions/extension-config.md — параметры конфигурации.
- @docs/framework/extensions/extension-usage.md — импорт и отложенная загрузка.
- @docs/framework/controllers/rendering.md — `renderExtension()` в контроллере.
