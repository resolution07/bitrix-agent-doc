---
title: "Параметр компонента типа CUSTOM"
description: "Как добавить интерактивный элемент управления в настройки компонента через TYPE=CUSTOM: JS_FILE, JS_EVENT, JS_DATA, объект данных функции и пример компонента map.google.view."
ai_summary: "TYPE=CUSTOM используют, когда стандартных элементов формы недостаточно: кнопка, карта, ползунок. Указывают JS_FILE с кодом отрисовки, JS_EVENT с функцией запуска и JS_DATA с данными. Функция получает объект с контейнером, input и callback-ами."
tags: [bitrix, components, custom-parameter, javascript, parameters-php]
---

# Параметр компонента типа CUSTOM

## Описание

В параметре `TYPE` используйте значение `CUSTOM`, когда стандартных настроек компонента недостаточно. Например, в форму настроек нужно добавить интерактивный элемент: кнопку, карту или ползунок.

Для `TYPE=CUSTOM` укажите три параметра:

- `JS_FILE` — путь к JS-файлу с кодом отрисовки интерфейса,
- `JS_EVENT` — имя функции, которую система вызывает после загрузки файла.
- `JS_DATA` — дополнительные данные для функции, которая указана в `JS_EVENT`.

Функция `JS_EVENT` получает объект с данными.

## Границы

- Покрывает: `TYPE=CUSTOM`, ключи `JS_FILE`, `JS_EVENT`, `JS_DATA`, объект данных функции отрисовки и пример `map.google.view`.
- Не покрывает: базовые типы параметров и структуру `.parameters.php`.
- Смежное — `@docs/framework/components/parameter-definition.md` — типы `TYPE`; `@docs/framework/components/parameters-php.md` — `.parameters.php`.

## Как выбрать

- Если хватает списка, строки или чекбокса — `LIST`, `STRING` или `CHECKBOX`.
- Если нужен интерактивный элемент (карта, ползунок) — `CUSTOM` с `JS_FILE`, `JS_EVENT` и `JS_DATA`.

## Параметры

```php
{
    data: JS_DATA,                      // JS_DATA из .parameters.php
    oCont: td,                          // контейнер для отрисовки интерфейса
    oInput: input,                      // input, в котором передается значение параметра на сервер при сохранении
    propertyID: "MAP_DATA",             // название параметра
    propertyParams: { /*...*/ },        // полное описание параметра из .parameters.php
    fChange: function() { /*...*/ },    // callback для вызова при изменении параметра
    getElements: function() { /*...*/ } // возвращает объект со всеми параметрами компонента
}
```

## Пример

Пример массива `$arComponentParameters` с `TYPE=CUSTOM` можно посмотреть в системном компоненте `map.google.view`.

Файл `.parameters.php` содержит параметр `MAP_DATA`.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true)
{
    die();
}

use Bitrix\Main\Localization\Loc;

$arComponentParameters = [
   // ...
   'MAP_DATA' => [
       'NAME' => Loc::getMessage('MYMS_PARAM_DATA'),
       'TYPE' => 'CUSTOM',
       'JS_FILE' => '/bitrix/components/bitrix/map.google.view/settings/settings.js',
       'JS_EVENT' => 'OnGoogleMapSettingsEdit',
       'JS_DATA' => LANGUAGE_ID.'||'.Loc::getMessage('MYMS_PARAM_DATA_SET'),
       'DEFAULT' => serialize([
           'google_lat' => Loc::getMessage('MYMS_PARAM_DATA_DEFAULT_LAT'),
           'google_lon' => Loc::getMessage('MYMS_PARAM_DATA_DEFAULT_LON'),
           'google_scale' => 13
       ]),
       'PARENT' => 'BASE',
    ],
   // ...
];
```

Файл с кодом интерфейса — `/bitrix/components/bitrix/map.google.view/settings/settings.js`. Функция `JCEditorOpener` создает кнопку, которая открывает модальное окно с настройками карты.

```javascript
function JCEditorOpener(arParams)
{
    this.jsOptions = arParams.data.split('||');
    this.arParams = arParams;
    var obButton = document.createElement('BUTTON');     //создать кнопку
    this.arParams.oCont.appendChild(obButton);           // добавить в контейнер

    obButton.innerHTML = this.jsOptions[1];              //текст из JS_DATA

    obButton.onclick = BX.delegate(this.btnClick, this); // callback
    this.saveData = BX.delegate(this.__saveData, this);
}
```

Код файла `/bitrix/components/bitrix/map.google.view/settings/settings.php` определяет внешний вид окна.

```php
<!-- Заголовок и описание -->
<?php
use Bitrix\Main\Localization\Loc;

$obJSPopup->ShowTitlebar();
$obJSPopup->StartDescription('bx-edit-menu');
?>
    <p><b><?= Loc::getMessage('MYMV_SET_POPUP_WINDOW_TITLE') ?></b></p>
    <p class="note"><?= Loc::getMessage('MYMV_SET_POPUP_WINDOW_DESCRIPTION') ?></p>

<!-- Блок контента  -->
<?php
$obJSPopup->StartContent();
?>
...

<!-- Блок кнопок  -->
<?php
$obJSPopup->StartButtons();
?>

<!-- Кнопка сохранения настроек  -->
<input type="submit" value="<?= Loc::getMessage('MYMV_SET_SUBMIT'); ?>" onclick="return jsGoogleCE.__saveChanges();" class="adm-btn-save"/>

<!-- Кнопка отмены  -->
<?php
$obJSPopup->ShowStandardButtons(['cancel']);
$obJSPopup->EndButtons();
?>
```

Функция `__saveChanges()` собирает, сериализует данные в строку и записывает в `oInput`. Код сериализации можно посмотреть в файле `settings_load.js`. Десериализация происходит из `$arParams['~MAP_DATA']`.

Все надписи для типа `CUSTOM` выводите через `GetMessage` и размещайте в папке компонента в файле `lang/ru/.parameters.php`.

## Антипаттерны

### ❌ Текст кнопок и подсказок прямо в JS
**Почему плохо:** надписи не переводятся, а при смене языка интерфейса остаются на исходном.
**Как надо:** передавать текст через `Loc::getMessage()` в `JS_DATA` или выводить в `settings.php`.

### ❌ Отсутствие `JS_EVENT`
**Почему плохо:** файл `JS_FILE` загрузится, но функция отрисовки не вызовется — параметр останется пустым.
**Как надо:** указывать `JS_FILE`, `JS_EVENT` и `JS_DATA` вместе.

## Чек-лист

- [ ] Заданы все три ключа: `JS_FILE`, `JS_EVENT` и `JS_DATA`?
- [ ] Надписи переданы через `Loc::getMessage()`, а не зашиты в JS?
- [ ] Значение параметра записывается в `oInput` при сохранении?
- [ ] Функция `JS_EVENT` получает объект с `oCont`, `oInput` и `fChange`?
- [ ] Языковые фразы лежат в `lang/ru/.parameters.php` компонента?

## Связанные разделы

- @docs/framework/components/parameter-definition.md — базовые типы параметров.
- @docs/framework/components/parameters-php.md — структура `.parameters.php`.
- @docs/framework/components/component-conventions.md — общие правила компонента.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
- @docs/advanced/localization/language-files.md — языковые файлы компонента.
