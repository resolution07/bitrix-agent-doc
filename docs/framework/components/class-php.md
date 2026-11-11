---
title: "Файл class.php компонента Bitrix"
description: "Логика компонента в class.php: класс-наследник CBitrixComponent, метод executeComponent, кеширование через startResultCache, защита от прямого доступа через B_PROLOG_INCLUDED."
ai_summary: "class.php содержит класс компонента, наследующий CBitrixComponent. В executeComponent() проверяется кеш через startResultCache(): при отсутствии кеша формируется $arResult и подключается шаблон includeComponentTemplate(). Первая строка файла защищает компонент от прямого доступа."
tags: [bitrix, components, class-php, cbitrixcomponent, caching]
---

# Файл class.php компонента Bitrix

## Описание

Файл `class.php` содержит логику компонента. Класс компонента наследуется от `CBitrixComponent`, основная точка входа — метод `executeComponent()`.

## Пример

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

class MyComponent extends CBitrixComponent
{
    public function executeComponent()
    {
        // Проверяем кеш. Если кеша нет, startResultCache() вернет true
        // и код внутри условия выполнится для генерации данных
        // Если кеш есть — вернет false, и данные будут взяты из кеша
        if ($this->startResultCache())
        {
            // Формируем массив $arResult
            $this->initResult();
            // Подключаем шаблон компонента
            $this->includeComponentTemplate();
        }
    }

    private function initResult(): void
    {
        $this->arResult['KEY'] = 'value';
    }
}
```

Пояснение к коду:

1. Первая строка защищает компонент от прямого доступа для безопасности.

2. Компоненты используют кеширование для повышения производительности. Если данные закешированы, они извлекаются, ускоряя загрузку.

3. Если данных нет в кеше, компонент запрашивает их и формирует массив `$arResult`, который передается в шаблон.

4. `$this->IncludeComponentTemplate();` подключает шаблон для отображения данных. Шаблон использует массив `$arResult` для генерации HTML.

5. После получения и отображения данных компонент может сохранить их в кеше для последующего использования.

## Связанные разделы

- @docs/performance/caching/overview.md — кеширование компонентов.
- @docs/framework/components/component-structure.md — структура папки компонента.
- @docs/framework/components/component-basics.md — работа с $arParams и $arResult.
