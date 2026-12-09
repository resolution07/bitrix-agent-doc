---
title: "Безопасный вывод результатов поиска"
description: "Поля результата TITLE_FORMATED, BODY_FORMATED, URL и исходные значения с префиксом ~, проверка схемы ссылки и экранирование."
ai_summary: "GetNext() готовит TITLE_FORMATED и BODY_FORMATED: они уже экранированы и содержат разметку подсветки. Исходные значения лежат в ключах с ~ и требуют экранирования. URL надо проверять на схему: разрешены относительный адрес и http/https."
tags: [bitrix, search, csearch, output, xss, escaping]
---

# Безопасный вывод результатов поиска

## Описание

Строка результата содержит данные документа и подготовленные поля для интерфейса. Набор может зависеть от поискового движка и источника, но основной сценарий использует `ID`, `MODULE_ID`, `ITEM_ID`, `TITLE`, `TAGS`, `URL`, `DATE_CHANGE` и `FULL_DATE_CHANGE`.

Метод `GetNext()` готовит строковые поля для вывода и добавляет исходным значениям ключи с префиксом `~`. HTML-экранирование не проверяет URI-схему. Поэтому исходный адрес читают из `~URL`, разрешают относительный URL и схемы `http` или `https`, а затем вызывают `htmlspecialcharsbx()`.

Поля `TITLE_FORMATED` и `BODY_FORMATED` содержат экранированный текст и HTML-разметку подсветки. Не вызывайте для них `htmlspecialcharsbx()`, иначе пользователь увидит теги как текст.

## Границы

- Покрывает: поля `TITLE_FORMATED`, `BODY_FORMATED`, `URL`, исходные значения с префиксом `~`, проверку схемы и `htmlspecialcharsbx()`.
- Не покрывает: сортировку и навигацию, динамические URL.
- Смежное — `@docs/modules/search/search/sorting-and-results.md`, `@docs/modules/search/events/url-events.md`.

## Как выбрать

- Если поле уже подготовлено (`TITLE_FORMATED`) — выводить как есть.
- Если значение исходное (`~TITLE`) — экранировать через `htmlspecialcharsbx()`.
- Если адрес берётся из `~URL` — разрешать относительный, `http` и `https`, иначе пустая строка.

## Параметры

- `TITLE_FORMATED` — экранированный заголовок с разметкой подсветки.
- `BODY_FORMATED` — экранированный фрагмент текста с разметкой подсветки.
- `URL` — адрес результата с подставленными значениями сайта.
- `~URL`, `~TITLE` — исходные значения без подготовки, требуют экранирования.
- `SAFE_URL` — вычисленный в примере адрес, прошедший проверку схемы.

Метод `Fetch()` возвращает строку без общей подготовки `GetNext()`. Если строка содержит `TITLE`, а форматтер не передал `TITLE_FORMATED`, метод формирует заголовок и доступный текст сам. Остальные поля экранируйте перед выводом.

## Пример

Подготовка адреса и вывод результата:

```php
$url = trim((string)($item['~URL'] ?? ''));
$hasControlChars = preg_match('/[\x00-\x1F\x7F]/', $url) !== 0;
$scheme = $hasControlChars ? false : parse_url($url, PHP_URL_SCHEME);

$isRelativeUrl = $url !== ''
    && !$hasControlChars
    && $scheme === null
    && !str_starts_with($url, '//');
$isAllowedAbsoluteUrl = is_string($scheme)
    && in_array(mb_strtolower($scheme), ['http', 'https'], true);

$item['SAFE_URL'] = $isRelativeUrl || $isAllowedAbsoluteUrl
    ? htmlspecialcharsbx($url)
    : '';
```

```php
<?php foreach ($items as $item): ?>
    <article class="search-result">
        <h2>
            <?php if ($item['SAFE_URL'] !== ''): ?>
                <a href="<?= $item['SAFE_URL'] ?>">
                    <?= $item['TITLE_FORMATED'] ?>
                </a>
            <?php else: ?>
                <?= $item['TITLE_FORMATED'] ?>
            <?php endif; ?>
        </h2>
        <?php if (($item['BODY_FORMATED'] ?? '') !== ''): ?>
            <div><?= $item['BODY_FORMATED'] ?></div>
        <?php endif; ?>
    </article>
<?php endforeach; ?>
```

## Антипаттерны

### ❌ Повторное экранирование `TITLE_FORMATED`
**Почему плохо:** поле уже экранировано, повторный вызов покажет разметку подсветки как текст.
**Как надо:** выводить подготовленные поля как есть.

### ❌ Вывод `~URL` без проверки схемы
**Почему плохо:** HTML-экранирование защищает атрибут от разрыва разметки, но не блокирует опасные протоколы.
**Как надо:** разрешать относительные адреса и проверенные `http` или `https`, остальные заменять пустой строкой.

### ❌ Вывод исходного заголовка без экранирования
**Почему плохо:** значение из индекса может содержать пользовательскую разметку и создать XSS.
**Как надо:** использовать `TITLE_FORMATED` либо экранировать исходное значение.

## Чек-лист

- [ ] `TITLE_FORMATED` и `BODY_FORMATED` выводятся без повторного экранирования?
- [ ] Исходные значения с префиксом `~` экранируются перед выводом?
- [ ] Схема `~URL` проверена и разрешены только относительный, `http` и `https`?
- [ ] Управляющие символы в адресе отбрасываются?
- [ ] Для полей из `Fetch()` без `GetNext()` выполнено экранирование?

## Связанные разделы

- @docs/modules/search/components/template-customization.md — вывод в шаблоне компонента.
- @docs/modules/search/search/sorting-and-results.md — `GetNext()`.
- @docs/modules/search/events/url-events.md — динамические URL.
