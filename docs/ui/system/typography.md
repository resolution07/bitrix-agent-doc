---
title: "Типографика: Headline и Text"
description: "Расширение ui.system.typography: создание заголовков Headline и текста Text, параметры size, tag, accent, align, transform, wrap и className."
ai_summary: "Headline и Text создают DOM-элементы через render(text, options). У Headline size обязателен (xl-lg-md-sm-xs), у Text необязателен и по умолчанию md. Параметры: tag, accent, align, transform, wrap, className. Текст добавляется как текстовое содержимое, HTML-разметка не интерпретируется."
tags: [bitrix, ui, typography, headline, text, javascript]
---

# Типографика: Headline и Text

## Описание

Типографика задает единый вид заголовков и текстовых фрагментов в интерфейсе. Компонент используют, когда нужно вывести название блока, подпись, описание или короткий текст в одной из стандартных типографических шкал.

В Bitrix Framework за типографику отвечает расширение `ui.system.typography`. В нем доступны классы `Headline` и `Text`. Для Vue-компонентов используется отдельное расширение `ui.system.typography.vue`.

```php
\Bitrix\Main\UI\Extension::load('ui.system.typography');
```

```js
import { Headline, Text } from 'ui.system.typography';
```

## Границы

- Покрывает: `Headline.render()` и `Text.render()` из `ui.system.typography`, параметры `size`, `tag`, `accent`, `align`, `transform`, `wrap`, `className`.
- Не покрывает: Vue-компоненты типографики, подключение расширений.
- Смежное — `@docs/ui/system/typography-vue.md`; подключение расширений — `@docs/framework/extensions/extension-usage.md`.

## Как выбрать

- Если нужен заголовок блока — `Headline` с `tag` от `h1` до `h3`.
- Если нужна подпись или описание — `Text` с размером из шкалы.

## Параметры

- `size` — размер заголовка или текста. Для `Headline` доступны `xl`, `lg`, `md`, `sm`, `xs`; для `Text` — `2xl`, `xl`, `lg`, `md`, `sm`, `xs`, `2xs`, `3xs`, `4xs`.
- `tag` — HTML-тег создаваемого элемента. Для `Headline` по умолчанию `div`, для `Text` — `span`.
- `accent` — логическое значение: `true` включает более насыщенное начертание.
- `align` — выравнивание: `left`, `center`, `right`, `justify`.
- `transform` — преобразование регистра: `uppercase`, `lowercase`, `capitalize`.
- `wrap` — поведение длинного текста: `truncate`, `break-words`, `break-all`.
- `className` — дополнительный CSS-класс: строка, массив строк или объект, где ключ — имя класса, а логическое значение определяет, добавлять ли класс.

`Headline.render(text, options)` и `Text.render(text, options)` возвращают `HTMLElement`. Для `Headline` параметр `size` обязателен; для `Text` при отсутствии размера используется `md`.

## Пример

Заголовок и текст с разными размерами:

```js
import { Headline } from 'ui.system.typography';

const title = Headline.render('Новые задачи', {
    size: 'lg',
    tag: 'h2',
});

document.getElementById('title-container').append(title);
```

```js
import { Text } from 'ui.system.typography';

const description = Text.render('Ответственный получит уведомление после изменения срока.', {
    size: 'sm',
    tag: 'p',
});

document.getElementById('description-container').append(description);
```

Дополнительные правила отображения:

```js
import { Text } from 'ui.system.typography';

const status = Text.render('ожидает проверки', {
    size: 'xs',
    accent: true,
    transform: 'uppercase',
    wrap: 'truncate',
    className: 'task-status',
});
```

Выбор класса по роли текста: `Headline` — для заголовка блока или группы элементов, `Text` — для описания, подписи, значения или короткого сообщения.

```js
const pageTitle = Headline.render('Отчет по сделкам', { size: 'xl', tag: 'h1' });
const sectionTitle = Headline.render('Активные сделки', { size: 'sm', tag: 'h3' });
const caption = Text.render('Обновлено сегодня', { size: '3xs' });
```

## Антипаттерны

### ❌ HTML-разметка в параметре text
```js
// ПЛОХО
Text.render('Срок <b>просрочен</b>', { size: 'sm' });
```
**Почему плохо:** текст из первого аргумента добавляется как текстовое содержимое, компонент выведет разметку как обычный текст — пользователь увидит теги.
**Как надо:** передавать чистый текст, а выделение задавать параметрами (`accent`, `className`) или отдельными элементами.

### ❌ Заголовок без обязательного size
```js
// ПЛОХО
Headline.render('Новые задачи');
```
**Почему плохо:** для `Headline` параметр `size` обязателен, без него заголовок не получит размер из типографической шкалы.
**Как надо:** передавать `size` из допустимых значений: `xl`, `lg`, `md`, `sm`, `xs`.

### ❌ div вместо семантического тега
```js
// ПЛОХО
Headline.render('Отчет по сделкам', { size: 'xl' });
```
**Почему плохо:** без `tag` компонент создает `div`, страница теряет структуру заголовков для скринридеров и поиска.
**Как надо:** указывать `tag: 'h1'`–`h3` в соответствии с уровнем заголовка.

## Чек-лист

- [ ] Передается ли в `render()` чистый текст без HTML?
- [ ] Задан ли `size` для `Headline`?
- [ ] Соответствует ли `tag` уровню заголовка на странице?
- [ ] Выбран ли размер из допустимых значений для `Headline` и `Text`?
- [ ] Передается ли `className` строкой, массивом или объектом?

## Связанные разделы

- @docs/ui/system/typography-vue.md — Vue-компоненты типографики.
- @docs/advanced/vue/bitrixvue-overview.md — работа с Vue в Bitrix Framework.
- @docs/framework/extensions/extension-usage.md — подключение расширений.
