---
title: "Рендеринг из контроллера"
description: "Методы renderView, renderComponent, renderComponentAjax и renderExtension: вывод представления, компонента и JS-расширения из действия контроллера."
ai_summary: "renderView() возвращает HTML из файла представления модуля, renderComponent() — результат компонента, renderExtension() — страницу с JS-расширением. renderComponentAjax() формирует JSON с html и assets для AJAX. Рендеринг доступен с версии 25.700.0."
tags: [bitrix, controllers, rendering, views, components, extensions]
---

# Рендеринг из контроллера

## Описание

Рендеринг выводит HTML-страницы, компоненты или JS-расширения из контроллера. Функционал доступен с версии `25.700.0` главного модуля.

Методы `renderView()` и `renderComponent()` возвращают HTML-ответ на основе `HttpResponse` и предназначены для HTTP-маршрутов. Не вызывайте действия с такими ответами через `BX.ajax.runAction()`: он ожидает JSON. Чтобы вернуть результат компонента через AJAX, используйте `renderComponentAjax()` — он формирует JSON-ответ с HTML и подключаемыми ресурсами.

`renderView()` возвращает HTML из файла представления. Переменные из второго аргумента доступны в шаблоне как обычные PHP-переменные. При относительном пути система определяет модуль по расположению файла контроллера: для `/local/modules/my.blog/lib/Controller/BlogController.php` представление ищется по пути `/local/modules/my.blog/views/blog/index.php`. Чтобы отключить общий шаблон сайта, передайте `withSiteTemplate: false`.

`renderComponent()` подключает компонент напрямую, если страница состоит из одного компонента. Параметры: `$name` — символьное имя компонента, `$template` — название шаблона, `$params` — ассоциативный массив параметров.

`renderExtension()` подключает JS-расширение и передает ему параметры. Точку входа `controllerEntrypoint` укажите в `config.php` расширения.

## Параметры

- `renderView($view, $params, $withSiteTemplate = true)` — HTML из представления.
- `renderComponent($name, $template, $params)` — результат компонента.
- `renderComponentAjax($name, $template, $params, $additionalResponseParams, $dataKeys)` — JSON с `html`, `assets`, `additionalParams`, `componentResult`.
- `renderExtension($name, $params)` — страница с расширением.

## Пример

```php
public function renderViewAction(): \Bitrix\Main\Engine\Response\Render\View
{
    return $this->renderView('content/index', [
        'title' => 'Новости',
    ]);
}
```

```php
public function componentAction(int $id): \Bitrix\Main\Engine\Response\Component
{
    return $this->renderComponentAjax('my.content:iblock.view', '', [
        'IBLOCK_ID' => $id,
    ]);
}
```

## Антипаттерны

### ❌ Вызов HTML-действия через `BX.ajax.runAction()`
**Почему плохо:** диспетчер ожидает JSON, а получает HTML-ответ, поэтому клиент не может разобрать результат.
**Как надо:** для AJAX использовать `renderComponentAjax()`.

### ❌ Ожидание серверного рендеринга от `renderExtension()`
**Почему плохо:** расширение выполняется в браузере, поэтому SEO-требования к странице не выполняются.
**Как надо:** использовать `renderExtension()` для интерфейсов без требований к SEO, а для контента — `renderView()` с компонентом.

## Связанные разделы

- @docs/framework/routing/public-pages.md — перенос публичной страницы на контроллер.
- @docs/framework/extensions/extension-usage.md — подключение расширений.
- @docs/framework/controllers/responses.md — другие типы ответов.
