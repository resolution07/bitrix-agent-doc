---
title: "Скелетон из HTML-шаблона: renderSkeleton"
description: "Функция renderSkeleton из ui.system.skeleton: загрузка HTML-шаблона заглушки, подстановка данных из localStorage, кеш и изолированные стили."
ai_summary: "renderSkeleton(path, root) асинхронно загружает HTML-шаблон и вставляет его в контейнер. В шаблоне работают записи Line() и Circle(), а {ключ} подставляет значение из localStorage модуля main.core. Шаблон кешируется, поэтому путь версионируют. Стили пишут в style внутри шаблона."
tags: [bitrix, ui, skeleton, javascript, template, localstorage]
---

# Скелетон из HTML-шаблона: renderSkeleton

## Описание

Функция `renderSkeleton(path, root)` асинхронно загружает HTML-шаблон по адресу `path` и вставляет его в контейнер `root`. В `path` передайте путь к HTML-шаблону, доступный браузеру. `Promise` можно не обрабатывать, если дальнейший код не зависит от завершения отрисовки.

В шаблоне можно использовать записи `Line()` и `Circle()`. При загрузке шаблона компонент заменит их на HTML соответствующих скелетонов.

```javascript
import { renderSkeleton } from 'ui.system.skeleton';

const root = document.getElementById('deal-card-skeleton');

renderSkeleton('/local/js/deal-card-skeleton.html?v=1', root);
```

```html
<div class="row">
    Circle(40)
    <div>
        Line(180, 14, 8)
        Line(120, 12, 8)
    </div>
</div>
<style>
    .row {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 16px;
    }
</style>
```

## Параметры

- `path` — путь к HTML-шаблону, доступный браузеру. Для сброса кеша после правок добавляйте версию: `?v=2`.
- `root` — контейнер, в который вставляется отрисованный шаблон.
- `{ключ}` в шаблоне — подстановка значения из `localStorage` модуля `main.core`.

Для каждого шаблона используйте отдельный контейнер. Не вызывайте `renderSkeleton()` повторно для элемента, в который скелетон уже отрисован.

## Пример

Подстановка сохраненных данных: сохраните значение через `localStorage.set()` до вызова `renderSkeleton()`.

```javascript
import { localStorage } from 'main.core';

localStorage.set('dealTitle', 'Сделка №42');
```

```html
<div class="deal-card-skeleton">
    <div class="deal-card-skeleton__title">{dealTitle}</div>
    Line(180, 12, 8)
</div>
```

Такой способ подходит для короткого текста, который нужно показать рядом со скелетоном до загрузки актуальных данных.

HTML-шаблон кешируется браузером и в памяти приложения до перезагрузки страницы. После правок шаблона добавляйте к пути версию, чтобы сбросить кеш: `renderSkeleton('/local/js/deal-card-skeleton.html?v=2', root);`.

Стили скелетона прописывайте в `<style>` внутри HTML-шаблона. Компонент отрисовывает содержимое в изолированной области, поэтому CSS основной страницы туда не доходит.

## Антипаттерны

### ❌ Стили скелетона во внешнем CSS страницы
```html
<!-- ПЛОХО: правило лежит в основном CSS -->
<div class="row">Line(180, 14, 8)</div>
```
**Почему плохо:** `renderSkeleton()` отрисовывает содержимое в изолированной области, CSS основной страницы туда не доходит — заглушка останется без верстки.
**Как надо:** переносить правила в `<style>` внутри самого HTML-шаблона.

### ❌ Повторный вызов renderSkeleton в тот же контейнер
```js
// ПЛОХО
renderSkeleton('/local/js/card.html', root);
renderSkeleton('/local/js/card.html', root);
```
**Почему плохо:** в контейнер добавляются две копии шаблона, разметка дублируется.
**Как надо:** один шаблон — один контейнер; для повторной отрисовки очистить контейнер или использовать новый узел.

### ❌ Правка шаблона без смены версии в пути
**Почему плохо:** шаблон кешируется браузером и в памяти приложения до перезагрузки страницы, поэтому изменения не видны.
**Как надо:** увеличивать параметр `?v=` в пути после каждой правки.

## Связанные разделы

- @docs/ui/system/skeleton.md — функции `Line` и `Circle`.
- @docs/ui/system/skeleton-vue.md — Vue-компоненты скелетона.
- @docs/framework/extensions/extension-usage.md — подключение расширений.
