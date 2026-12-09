---
title: "Конфигурация расширения: bundle.config.js и config.php"
description: "Параметры сборщика расширения: input, output, namespace, concat, treeshake, cssImages. Параметры config.php: js, css, rel, lang, skip_core, oninit, settings."
ai_summary: "bundle.config.js задает точку входа, пути бандлов, namespace и правила сборки. config.php определяет, какие файлы подключать и какие зависимости грузить: js, css, rel, lang, skip_core, oninit, settings. При сборке config.php обновляется автоматически."
tags: [bitrix, extensions, bundle-config, config-php, javascript]
---

# Конфигурация расширения: bundle.config.js и config.php

## Описание

Файл конфигурации сборщика `bundle.config.js` задает, что и как собирать. В базовой конфигурации указывают `input` — файл, для которого выполняется сборка, и `output` — путь к бандлу. Относительные пути обязательны.

Файлы CSS в `bundle.config.js` не указываются: их импортируют в файле, указанном в `input`. Например, `import './style.css';` в точке входа сборки.

Полный набор параметров включает `namespace` — неймспейс для экспортов (`BX.Main.Filter`), `concat` — списки файлов для принудительного объединения, `adjustConfigPhp` — разрешение сборщику менять `config.php`, `treeshake` — удаление неиспользуемого кода, `protected` — защиту от пересборки из родительской директории, `plugins` — настройки Babel и дополнительные плагины Rollup, `cssImages` — правила обработки изображений в CSS, `resolveFilesImport`, `browserslist`, `minification`, `transformClasses`, `sourceMaps` и `tests`.

Файл `config.php` определяет, какие файлы необходимо подключить на странице. При использовании `@bitrix/cli` он создается автоматически при сборке и обновляется по мере необходимости: если в JS появится зависимость, не указанная в `config.php`, она будет добавлена в `rel`.

## Границы

- Покрывает: параметры `bundle.config.js` — `input`, `output`, `namespace`, `concat`, `treeshake`, `cssImages` — и параметры `config.php`: `js`, `css`, `rel`, `lang`, `skip_core`, `oninit`, `settings`.
- Не покрывает: структуру директорий расширения и подключение расширения на странице.
- Смежное — `@docs/framework/extensions/extension-structure.md`, `@docs/framework/extensions/extension-usage.md`.

## Как выбрать

- Нужны стили в бандле — импортируйте CSS в файле, указанном в `input`.
- Нужна зависимость — `rel` в `config.php` или `import` в коде; при `adjustConfigPhp` правки перезаписываются.
- Нужно передать данные из PHP в JS — ключ `settings` и `Extension.getSettings()`.
- Нужно отключить автоматическое подключение ядра — `skip_core`.

## Параметры

- `input`, `output` — точка входа и путь бандла.
- `namespace` — объект JavaScript для экспортов.
- `adjustConfigPhp`, `treeshake`, `protected` — поведение сборщика.
- `css` / `js` — путь или массив путей к файлам.
- `rel` — имена расширений-зависимостей, подключаются рекурсивно.
- `lang`, `lang_additional` — языковые файлы и дополнительные фразы.
- `skip_core` — запрет автоматического подключения `main.core`.
- `oninit` — обработчик, изменяющий конфигурацию перед подключением.
- `settings` — настройки, доступные в JS через `Extension.getSettings()`.

## Пример

```javascript
module.exports = {
    input: './src/app.js',
    output: './dist/app.bundle.js',
};
```

```php
<?php if (!defined("B_PROLOG_INCLUDED") || B_PROLOG_INCLUDED !== true) die();

return [
    'css' => './dist/loader.bundle.css',
    'js' => './dist/loader.bundle.js',
    'rel' => [
        'main.core'
    ]
];
```

## Антипаттерны

### ❌ CSS, указанный только в `bundle.config.js`
**Почему плохо:** сборщик не включает стили в бандл, потому что список CSS формируется из импортов в точке входа.
**Как надо:** импортировать CSS в файле `input`, например `import './style.css';`.

### ❌ Ручная правка `config.php` при включенном `adjustConfigPhp`
**Почему плохо:** при следующей сборке сборщик перезапишет файл и удалит ручные изменения.
**Как надо:** описывать зависимости в коде через `import`, а `config.php` генерировать сборкой.

## Чек-лист

- [ ] CSS импортируется в файле `input`, а не указан только в `bundle.config.js`?
- [ ] `config.php` не правился вручную при включенном `adjustConfigPhp`?
- [ ] Зависимости описаны через `rel` или `import` в коде?
- [ ] Пути в `bundle.config.js` относительные?
- [ ] Данные для JS передаются через `settings`, а не вшиты в код?

## Связанные разделы

- @docs/framework/extensions/extension-structure.md — структура расширения.
- @docs/framework/extensions/create-extension.md — сборка и подключение.
- @docs/framework/extensions/extension-usage.md — импорт и отложенная загрузка.
