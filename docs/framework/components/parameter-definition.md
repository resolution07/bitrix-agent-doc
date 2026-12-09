---
title: "Описание параметра компонента: ключ PARAMETERS и TYPE"
description: "Формат записи параметра в PARAMETERS: PARENT, NAME, TYPE, REFRESH, MULTIPLE, VALUES, DEFAULT, HIDDEN. Типы LIST, STRING, CHECKBOX, CUSTOM, FILE, COLORPICKER и особые параметры VARIABLE_ALIASES и SEF_MODE."
ai_summary: "Каждый параметр в PARAMETERS описывается массивом с PARENT, NAME, TYPE, REFRESH, MULTIPLE, VALUES, DEFAULT, COLS и HIDDEN. TYPE задает элемент управления: LIST, STRING, CHECKBOX, CUSTOM, FILE, COLORPICKER. Параметр, который используется в class.php, должен быть описан в .parameters.php. REFRESH перезагружает форму, VARIABLE_ALIASES и SEF_MODE описывают ЧПУ комплексного компонента."
tags: [bitrix, components, parameters, type, refresh, hidden, sef-mode]
---

# Описание параметра компонента: ключ PARAMETERS и TYPE

## Описание

Массив `PARAMETERS` в `.parameters.php` содержит параметры компонента. Каждый параметр описывается ассоциативным массивом: код параметра — ключ, настройки отображения и значения — элементы.

Тип элемента управления `TYPE` определяет, как параметр будет редактироваться в форме настроек. Для комплексных компонентов дополнительно описывают `VARIABLE_ALIASES` и `SEF_MODE`.

Параметр, который используется в `class.php`, должен быть описан в `.parameters.php`. Полный список параметров каждого компонента ведется самостоятельно, без общего `parameters_helper.php`.

## Границы

- Покрывает: запись параметра в `PARAMETERS` — `PARENT`, `NAME`, `TYPE`, `REFRESH`, `MULTIPLE`, `VALUES`, `DEFAULT`, `HIDDEN`, `VARIABLE_ALIASES`, `SEF_MODE`.
- Не покрывает: группы `GROUPS` и общую структуру `.parameters.php`.
- Смежное — `@docs/framework/components/parameters-php.md` — `.parameters.php`; `@docs/framework/components/custom-parameter-type.md` — `CUSTOM`.

## Как выбрать

- Если значения фиксированы — `LIST`, если свободный ввод — `STRING`.
- Если нужен переключатель — `CHECKBOX`, если файл или цвет — `FILE` или `COLORPICKER`.
- Если стандартных элементов недостаточно — `CUSTOM`.
- Если параметр служебный — `HIDDEN => 'Y'`, а не удаление из описания.

## Параметры

```php
"код параметра" => [
    "PARENT" => "код группы",  // если нет — ставится ADDITIONAL_SETTINGS
    "NAME" => "название параметра на текущем языке",
    "TYPE" => "тип элемента управления",
    "REFRESH" => "перегружать настройки или нет после выбора (N/Y)",
    "MULTIPLE" => "одиночное/множественное значение (N/Y)",
    "VALUES" => "массив значений для списка (TYPE = LIST)",
    "ADDITIONAL_VALUES" => "показывать поле для значений, вводимых вручную (Y/N)",
    "SIZE" => "число строк для списка (если нужен не выпадающий список)",
    "DEFAULT" => "значение по умолчанию",
    "COLS" => "ширина поля в символах",
    "HIDDEN" => "Y — скрыть параметр в форме настроек",
],
```

**Параметр TYPE** может принимать значения:

- `LIST` — выпадающий список;
- `STRING` — текстовое поле ввода;
- `CHECKBOX` — переключатель да/нет;
- `CUSTOM` — кастомные элементы управления;
- `FILE` — выбор файла;
- `COLORPICKER` — выбор цвета.

```php
$arComponentParameters['PARAMETERS']['COLOR'] = [
    'PARENT' => 'BASE',
    'NAME' => Loc::getMessage('MY_COMPONENT_COLOR'),
    'TYPE' => 'COLORPICKER',
    'DEFAULT' => 'FFFF00',
];
```

**Скрытый параметр.** Если параметр принимает участие в логике, но не должен редактироваться в визуальном редакторе, его описывают с `HIDDEN => 'Y'`:

```php
'INTERNAL_MODE' => [
    'PARENT' => 'BASE',
    'NAME' => Loc::getMessage('MY_COMPONENT_INTERNAL_MODE'),
    'TYPE' => 'STRING',
    'DEFAULT' => 'auto',
    'HIDDEN' => 'Y',
],
```

**Особые параметры**

- `SET_TITLE` и `CACHE_TIME` — стандартизованные параметры компонентов. `SET_TITLE` управляет заголовком страницы, `CACHE_TIME` определяет время кеширования. `CACHE_GROUPS` описывают отдельно, если компонент учитывает группы пользователя.
- `VARIABLE_ALIASES` — описывает переменные, которые комплексный компонент может получать из HTTP-запроса:

  ```php
  "внутреннее название переменной" => [
      "NAME" => "название переменной на текущем языке",
  ];
  ```

- `SEF_MODE` — описывает шаблоны путей в режиме ЧПУ:

  ```php
  "код шаблона пути" => [
      "NAME" => "название шаблона пути на текущем языке",
      "DEFAULT" => "шаблон пути по умолчанию",
      "VARIABLES" => "массив внутренних названий переменных",
  ];
  ```

## Пример

**Параметр REFRESH.** Параметр `REFRESH` перезагружает форму параметров после выбора значения. Это полезно, например, для фильтрации списка инфоблоков по типу.

```php
if (isset($arCurrentValues['IBLOCK_ID']) && (int)$arCurrentValues['IBLOCK_ID'] > 0)
{
    $arPropList = [];
    $rsProps = \Bitrix\Iblock\PropertyTable::getList([
        'select' => ['ID', 'NAME'],
        'filter' => ['=IBLOCK_ID' => (int)$arCurrentValues['IBLOCK_ID']],
        'order' => ['SORT' => 'ASC'],
    ]);

    while ($arProp = $rsProps->fetch())
    {
        $arPropList[$arProp['ID']] = $arProp['NAME'];
    }

    $arComponentParameters['PARAMETERS']['PROP_LIST'] = [
        'PARENT' => 'DATA_SOURCE',
        'NAME' => Loc::getMessage('MY_COMPONENT_PROP_LIST'),
        'TYPE' => 'LIST',
        'VALUES' => $arPropList,
    ];
}
```

## Антипаттерны

### ❌ Параметр без `PARENT`

**Почему плохо:** параметр попадет в `ADDITIONAL_SETTINGS`, и форма настроек станет неструктурированной.

**Как надо:** явно указывать `PARENT` с кодом подходящей группы (`DATA_SOURCE` для источника данных, `VISUAL` для внешнего вида).

### ❌ Параметр используется в `class.php`, но отсутствует в `.parameters.php`

**Почему плохо:** параметр нельзя настроить через визуальный редактор, значение по умолчанию остается скрытым.

**Как надо:** описывать весь список параметров, включая унаследованные, `CACHE_TIME` и `CACHE_GROUPS`.

### ❌ Подключение общего `parameters_helper.php`

**Почему плохо:** компонент теряет собственный список параметров и зависит от внутренней структуры другого компонента.

**Как надо:** каждый `.parameters.php` содержит полный список параметров самостоятельно.

### ❌ `REFRESH => 'Y'` для всех параметров

**Почему плохо:** каждый выбор перезагружает всю форму настроек, редактор работает медленно.

**Как надо:** включать `REFRESH` только для параметров, от которых зависит состав других полей.

### ❌ Значения `TYPE` вне допустимого списка

**Почему плохо:** форма параметров не отрисует элемент управления, параметр нельзя задать.

**Как надо:** использовать `LIST`, `STRING`, `CHECKBOX`, `CUSTOM`, `FILE` или `COLORPICKER`.

## Чек-лист

- [ ] У каждого параметра задан `PARENT` с кодом существующей группы?
- [ ] `TYPE` входит в допустимый список (`LIST`, `STRING`, `CHECKBOX`, `CUSTOM`, `FILE`, `COLORPICKER`)?
- [ ] Используемый в `class.php` параметр описан в `.parameters.php`?
- [ ] `REFRESH => 'Y'` стоит только у параметров, от которых зависят другие поля?
- [ ] Для комплексного компонента описаны `VARIABLE_ALIASES` и `SEF_MODE`?

## Связанные разделы

- @docs/framework/components/parameters-php.md — общая структура `.parameters.php` и группы.
- @docs/framework/components/custom-parameter-type.md — параметры `TYPE=CUSTOM`.
- @docs/framework/components/component-inheritance.md — полный список параметров дочернего компонента.
- @docs/advanced/localization/language-files.md — подсказки к параметрам через `_TIP`.
