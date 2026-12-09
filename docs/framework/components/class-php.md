---
title: "Файл class.php компонента Bitrix"
description: "Логика компонента в class.php: класс-наследник CBitrixComponent, Loc::loadMessages, executeComponent, кеширование через startResultCache и защита от прямого доступа через B_PROLOG_INCLUDED."
ai_summary: "class.php содержит класс компонента, наследующий CBitrixComponent. В начале файла стоит проверка B_PROLOG_INCLUDED, затем Loc::loadMessages(__FILE__) для lang/<lang>/class.php. В executeComponent() проверяется кеш через startResultCache(): при отсутствии кеша формируется $arResult и подключается шаблон includeComponentTemplate(). Родительский компонент подключают только здесь через CBitrixComponent::includeComponentClass()."
tags: [bitrix, components, class-php, cbitrixcomponent, caching, localization, inheritance]
---

# Файл class.php компонента Bitrix

## Описание

Файл `class.php` содержит логику компонента. Класс компонента наследуется от `CBitrixComponent`, основная точка входа — метод `executeComponent()`.

В начале `class.php` ставят защиту от прямого доступа и загружают языковой файл класса:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

Loc::loadMessages(__FILE__);
```

`Loc::loadMessages(__FILE__)` в `class.php` обязателен, если класс использует `Loc::getMessage()`. Ядро при подключении класса ищет `lang/<lang>/component.php`, а не `lang/<lang>/class.php`, поэтому класс загружает свой языковой файл сам.

## Границы

- Покрывает: класс-наследник `CBitrixComponent`, `executeComponent()`, `Loc::loadMessages(__FILE__)`, `startResultCache()`, `includeComponentTemplate()` и `includeComponentClass()`.
- Не покрывает: структуру папки компонента и полный список правил проектирования.
- Смежное — `@docs/framework/components/component-structure.md` — структура папки; `@docs/framework/components/component-conventions.md` — правила компонента.

## Как выбрать

- Если компонент новый — логика в `class.php`.
- Если в системном компоненте нет класса — используется `component.php`.

## Пример

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

Loc::loadMessages(__FILE__);

class MyComponent extends CBitrixComponent
{
    public function executeComponent()
    {
        // Проверяем кеш. Если кеша нет, startResultCache() вернет true
        // и код внутри условия выполнится для генерации данных.
        // Если кеш есть — вернет false, и данные будут взяты из кеша.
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
        $this->arResult['TITLE'] = (string)Loc::getMessage('MY_COMPONENT_TITLE');
    }
}
```

Пояснение к коду:

1. Проверка `B_PROLOG_INCLUDED` защищает компонент от прямого доступа.
2. `Loc::loadMessages(__FILE__)` подключает `lang/<lang>/class.php`.
3. Компоненты используют кеширование для повышения производительности.
4. Если данных нет в кеше, компонент запрашивает их и формирует массив `$arResult`, который передается в шаблон.
5. `$this->includeComponentTemplate()` подключает шаблон для отображения данных.
6. После получения и отображения данных компонент сохраняет их в кеше для последующего использования.

## Наследование

Если компонент наследует другой компонент, родительский класс подключают только в `class.php`:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

CBitrixComponent::includeComponentClass('vendor:main.list');

class HomeBannerComponent extends MainListComponent
{
}
```

Нельзя подключать родительский класс через `require_once` с относительным путем:

```php
// Плохо
require_once __DIR__ . '/../main.list/class.php';
```

В шаблоне, `result_modifier.php`, `component_epilog.php`, `section.php`, `.parameters.php` и `.description.php` родительский класс не подключают. Подробнее — в статье `@docs/framework/components/component-inheritance.md`.

## Антипаттерны

### ❌ Нет `Loc::loadMessages(__FILE__)` при использовании фраз в `class.php`

**Почему плохо:** фразы класса не загрузятся, потому что ядро ищет `lang/<lang>/component.php`, а не `lang/<lang>/class.php`.

**Как надо:** добавлять `Loc::loadMessages(__FILE__)` после проверки `B_PROLOG_INCLUDED`, если класс использует `Loc::getMessage()`.

### ❌ `require_once` класса родителя

**Почему плохо:** ручной путь обходит карту классов компонентов и может привести к повторному объявлению класса.

**Как надо:** `CBitrixComponent::includeComponentClass('vendor:main.list')`.

### ❌ Бизнес-логика в `template.php`

**Почему плохо:** шаблон нельзя переиспользовать и протестировать, а логика дублируется.

**Как надо:** готовить данные в `class.php` и передавать их в `$arResult`.

## Чек-лист

- [ ] `class.php` начинается с проверки `B_PROLOG_INCLUDED`?
- [ ] `Loc::loadMessages(__FILE__)` вызван в `class.php` при использовании `Loc::getMessage()`?
- [ ] Родительский класс подключен через `CBitrixComponent::includeComponentClass()`?
- [ ] `$arResult` формируется в `executeComponent()` до `includeComponentTemplate()`?
- [ ] Кеш проверяется через `startResultCache()` до формирования `$arResult`?

## Связанные разделы

- @docs/framework/components/component-conventions.md — общие правила компонента.
- @docs/framework/components/component-inheritance.md — наследование компонентов.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
- @docs/performance/caching/overview.md — кеширование компонентов.
- @docs/framework/components/component-structure.md — структура папки компонента.
- @docs/framework/components/component-basics.md — работа с `$arParams` и `$arResult`.
