---
title: "XSS: экранирование JavaScript и JSON"
description: "Экранирование данных для JavaScript в Bitrix: CUtil::JSEscape, Text.encode из main.core, двойное экранирование и безопасный вывод JSON через Json::encode."
ai_summary: "Метод CUtil::JSEscape экранирует спецсимволы JavaScript и подходит для строк в кавычках. В обработчиках событий и атрибутах с JavaScript нужно двойное экранирование: сначала JSEscape, затем htmlspecialcharsbx. Json::encode экранирует спецсимволы и защищает вывод JSON в script."
tags: [bitrix, security, xss, javascript, jsescape, json, main-core]
---

# XSS: экранирование JavaScript и JSON

## Описание

Данные, попадающие в JavaScript, требуют отдельного экранирования: HTML-экранирование
не защищает строковый литерал, а JavaScript-экранирование не защищает разметку.
Если значение выводится и в HTML, и в скрипт, применяют оба преобразования.

## Границы

- Покрывает: `CUtil::JSEscape`, `BX.Text.encode`, `Text` из `main.core`, `Json::encode`, двойное экранирование.
- Не покрывает: экранирование HTML и вывод данных в шаблоне компонента.
- Смежное — `@docs/security/xss.md`; вывод в шаблоне — `@docs/security/xss-component-output.md`.

## Как выбрать

- Значение в строке JavaScript — `CUtil::JSEscape()` в кавычках.
- Значение в обработчике события — `JSEscape()` и затем `htmlspecialcharsbx()`.
- Данные в JSON внутри `<script>` — `Json::encode()`.

## Параметры

- `CUtil::JSEscape` — экранирует спецсимволы JavaScript `'`, `"`, `\`, `\n`, `\r`.
  Подходит для строк, заключенных в кавычки.
- `BX.Text.encode` и `Text.encode` из `main.core` — экранируют HTML внутри
  JavaScript на клиенте.
- `Bitrix\Main\Web\Json::encode` — преобразует данные в JSON, экранирует
  спецсимволы и добавляет Unicode-экранирование.

## Пример

Экранирование строки для JavaScript:

```php
// Правильно: строка в кавычках, спецсимволы экранированы
<script>
  var foo = '<?= CUtil::JSEscape($foo) ?>';
</script>

// Неправильно: без кавычек код выполнится как есть
<script>
  var foo = <?= CUtil::JSEscape($foo) ?>;
</script>
```

Экранирование на клиенте через библиотеку `main.core`:

```js
const valueNotSafe = '<script>alert(1)</script>';
const valueEscaped = BX.Text.encode(valueNotSafe); // &lt;script&gt;alert(1)&lt;/script&gt;
const yetValueNotSafe = BX.Text.decode(valueEscaped); // <script>alert(1)</script>
```

```js
import { Text } from 'main.core';

const valueEscaped = Text.encode(valueNotSafe);
```

Двойное экранирование — в обработчиках событий `onclick`, `onload`, в атрибутах с
JavaScript (`href="javascript:..."`) и в шаблонах динамических скриптов:

```php
<?php
// Сначала экранируем для JS, затем для HTML
$someData = CUtil::JSEscape($foo);
$someData = htmlspecialcharsbx($someData);
?>
<a href="#" onclick="doSome('<?= $someData ?>');">Click</a>
```

Безопасный вывод JSON:

```php
<?php
// Массив с пользовательскими данными
$foo = ['key' => $userInput];
?>
<script>
  // Безопасный вывод: <script> и другие спецсимволы экранированы
      var foo = <?= Bitrix\Main\Web\Json::encode($foo) ?>;
</script>
```

## Антипаттерны

### ❌ `JSEscape()` без кавычек вокруг значения

```php
// ПЛОХО
var foo = <?= CUtil::JSEscape($foo) ?>;
```

**Почему плохо:** экранирование рассчитано на строку в кавычках. Без кавычек
значение подставляется как выражение JavaScript и может выполниться как код.

**Как надо:** всегда заключать результат в кавычки: `var foo = '...';`.

### ❌ Одинарное экранирование в обработчике события

```php
// ПЛОХО
<a href="#" onclick="doSome('<?= CUtil::JSEscape($foo) ?>');">
```

**Почему плохо:** значение попадает в HTML-атрибут, где кавычка или `<` выходят из
контекста скрипта и ломают разметку — возможна инъекция.

**Как надо:** экранировать дважды: `CUtil::JSEscape()`, затем
`htmlspecialcharsbx()`.

### ❌ `json_encode()` без флагов в `<script>`

```php
// ПЛОХО
var foo = <?= json_encode($foo) ?>;
```

**Почему плохо:** в данных может встретиться `</script>`, который закроет блок
скрипта, и остаток значения выполнится как HTML.

**Как надо:** использовать `Bitrix\Main\Web\Json::encode()`, который экранирует
спецсимволы и добавляет Unicode-экранирование.

## Чек-лист

- [ ] Результат `CUtil::JSEscape()` заключен в кавычки?
- [ ] В обработчиках событий применено двойное экранирование?
- [ ] JSON выводится через `Bitrix\Main\Web\Json::encode()`?
- [ ] В `<script>` не используется `json_encode()` без флагов?

## Связанные разделы

- @docs/security/xss.md — экранирование HTML и атрибутов.
- @docs/security/xss-component-output.md — вывод в шаблоне компонента.
- @docs/security/sanitizer.md — очистка пользовательского HTML.
