---
title: "JavaScript компонента: script.js, BX.namespace и инициализация"
description: "Правильный подход к JS части компонента Bitrix: script.js с BX.namespace и классом, инициализация в template.php через BX.ready и Json::encode, component_epilog только как исключение."
ai_summary: "JS компонента оформляют в script.js: IIFE, BX.namespace, класс или объект BX.Проект.Компонент без побочных эффектов при загрузке. Инициализацию выполняют в template.php через BX.ready и new BX.Проект.Компонент(Json::encode($config)). component_epilog.php используют только как исключение, когда конфигурацию нужно пересчитать после кеша."
tags: [bitrix, components, javascript, script-js, bx-namespace, json, component-epilog]
---

# JavaScript компонента: script.js, BX.namespace и инициализация

## Описание

Клиентская часть компонента делится на две части:

1. `script.js` — код класса или объекта, без запуска при загрузке файла.
2. `template.php` — bootstrap: дождаться DOM и создать экземпляр с конфигурацией.

Bitrix автоматически подключает `script.js` из папки шаблона компонента через `AddHeadScript()`. Вручную подключать этот файл через `<script src>` не нужно.

## Границы

- Покрывает: `script.js` шаблона, `BX.namespace()`, класс `BX.Project.*`, инициализацию через `BX.ready()` и `Json::encode()`.
- Не покрывает: серверную логику компонента и языковые файлы.
- Смежное — `@docs/framework/components/component-conventions.md` — правила компонента; `@docs/framework/components/component-structure.md` — структура папки.

## Как выбрать

- Если конфигурация кладется в кешируемый `$arResult` — bootstrap в `template.php`.
- Если конфигурация пересчитывается после кеша — bootstrap в `component_epilog.php`.

## 1. Файл script.js

`script.js` лежит в папке шаблона:

```text
/local/components/vendor.module/component.name/templates/.default/
├── template.php
├── script.js
├── style.css
└── lang/
```

Правильная структура:

```js
(function () {
    'use strict';

    BX.namespace('BX.Vendor');

    BX.Vendor.LeasingCalculator = function (config) {
        config = config || {};

        const form = document.querySelector('[data-leasing-calc]');

        if (!form || form.dataset.leasingCalcReady === 'true') {
            return;
        }

        // Инициализация состояния, поиск элементов, обработчики.
        form.dataset.leasingCalcReady = 'true';
    };
})();
```

Правила:

- файл оборачивают в IIFE;
- включают `'use strict'`;
- namespace регистрируют через `BX.namespace('BX.Project')`;
- класс или объект кладут в `BX.Project.ComponentName`;
- при загрузке файла не создают экземпляр и не трогают DOM;
- вся логика запускается из конструктора или метода `init()`;
- для повторного вызова предусматривают защиту от двойной инициализации;
- если компонентов на странице может быть несколько, ищут элементы внутри переданного root-контейнера, а не через `document`.

### ❌ Плохо

```js
BX.ready(function () {
    const form = document.querySelector('[data-leasing-calc]');
    // вся логика сразу при подключении script.js
});
```

**Почему плохо:** `script.js` начинает работать сам по себе, его нельзя переиспользовать, а порядок инициализации зависит от места подключения.

**Как надо:** экспортировать класс или объект и запускать его из `template.php`.

## 2. Инициализация в template.php

Bootstrap пишут в `template.php`:

```php
<?php

use Bitrix\Main\Web\Json;

/** @var array $arResult */

$config = is_array($arResult['CONFIG'] ?? null) ? $arResult['CONFIG'] : [];
?>

<script>
    BX.ready(function () {
        new BX.Vendor.LeasingCalculator(<?= Json::encode($config) ?>);
    });
</script>
```

Правила:

- инициализация выполняется в `template.php`;
- используется `BX.ready()`;
- конфигурация передается через `Bitrix\Main\Web\Json::encode()`;
- не собирают JSON вручную конкатенацией строк;
- не передают в JS замыкания, объекты и HTML;
- в конфигурацию кладут только сериализуемые данные: числа, строки, массивы, boolean;
- сообщения передают через `Loc::getMessage()` на PHP-стороне.

`Json::encode()` использует `JSON_HEX_TAG`, поэтому строки безопасны для вставки внутрь `<script>`.

### ❌ Плохо

```php
<script>
    new BX.Vendor.LeasingCalculator({
        price: <?= $price ?>,
        name: '<?= $name ?>'
    });
</script>
```

**Почему плохо:** ручная конкатенация ломает JSON на кавычках, переводах строк и `</script>`.

**Как надо:** собрать массив в PHP и передать через `Json::encode()`.

## 3. component_epilog.php как исключение

По умолчанию `component_epilog.php` не используют для инициализации JS. Это файл для серверных действий после шаблона: подключение форм, дополнительных компонентов, регистрация данных.

Исключение — когда конфигурация для JS нельзя положить в кешируемый `$arResult`. Например, в `vendor:calculator` часть конфигурации зависит от актуальных курсов валют и пересчитывается методом компонента `getFrontendConfig()` уже после кеша.

В таком случае bootstrap переносят в `component_epilog.php`:

```php
<?php

use Bitrix\Main\Web\Json;

global $APPLICATION;

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) {
    die();
}

/** @var CBitrixComponent $component */

$config = isset($component) && method_exists($component, 'getFrontendConfig')
    ? $component->getFrontendConfig()
    : (is_array($arResult['CONFIG'] ?? null) ? $arResult['CONFIG'] : []);
?>

<script>
    BX.ready(function () {
        new BX.Vendor.LeasingCalculator(<?= Json::encode($config) ?>);
    });
</script>
```

Правила для исключения:

- в `component_epilog.php` остается только bootstrap;
- класс и вся логика остаются в `script.js`;
- конфигурация все равно передается через `Json::encode()`;
- если данные можно положить в `$arResult`, инициализацию возвращают в `template.php`.

### ❌ Плохо

```php
// component_epilog.php
?>
<script>
    document.querySelectorAll('[data-leasing-calc]').forEach(function (form) {
        // вся бизнес-логика калькулятора
    });
</script>
```

**Почему плохо:** JS-логика размазывается по PHP-файлу, не кешируется как `script.js`, дублируется и плохо тестируется.

**Как надо:** оставить в `component_epilog.php` только `new BX.Vendor.LeasingCalculator(...)`.

## 4. Несколько экземпляров компонента

Если компонент может встречаться на странице несколько раз:

- не используют `id` без уникального суффикса;
- ищут элементы внутри root-контейнера;
- передают root в конструктор;
- защищаются от повторной инициализации через `data-*`-флаг.

```js
BX.Vendor.Example = function (root, config) {
    if (!root || root.dataset.exampleReady === 'true') {
        return;
    }

    // ...
    root.dataset.exampleReady = 'true';
};
```

## Чек-лист

- [ ] JS-код лежит в `script.js` и обернут в IIFE с `'use strict'`?
- [ ] Namespace зарегистрирован через `BX.namespace()`, класс лежит в `BX.Project.*`?
- [ ] При загрузке `script.js` нет побочных эффектов и работы с DOM?
- [ ] Конфигурация передается через `Json::encode()`, без ручной конкатенации?
- [ ] Есть защита от повторной инициализации через `data-*`-флаг?
- [ ] Для нескольких экземпляров поиск идет внутри root-контейнера, а не по `document`?

## Связанные разделы

- @docs/framework/components/component-conventions.md — общие правила компонента.
- @docs/framework/components/component-structure.md — структура папки компонента.
- @docs/cms-basics/site-templates/template-conventions.md — правила шаблонов и подключения ресурсов.
- @docs/ui/main/popup-create.md — примеры работы с `BX.*` в интерфейсе.
