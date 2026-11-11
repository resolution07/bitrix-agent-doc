---
title: "Описание параметра компонента: ключ PARAMETERS и TYPE"
description: "Формат записи параметра в PARAMETERS: PARENT, NAME, TYPE, REFRESH, MULTIPLE, VALUES, DEFAULT. Типы LIST, STRING, CHECKBOX, CUSTOM, FILE, COLORPICKER и особые параметры VARIABLE_ALIASES и SEF_MODE."
ai_summary: "Каждый параметр в PARAMETERS описывается массивом с PARENT, NAME, TYPE, REFRESH, MULTIPLE, VALUES, DEFAULT, COLS. TYPE задаёт элемент управления: LIST, STRING, CHECKBOX, CUSTOM, FILE, COLORPICKER. REFRESH перезагружает форму, VARIABLE_ALIASES и SEF_MODE описывают ЧПУ комплексного компонента."
tags: [bitrix, components, parameters, type, refresh, sef-mode]
---

# Описание параметра компонента: ключ PARAMETERS и TYPE

## Описание

Массив `PARAMETERS` в `.parameters.php` содержит параметры компонента. Каждый параметр описывается ассоциативным массивом: код параметра — ключ, настройки отображения и значения — элементы.

Тип элемента управления `TYPE` определяет, как параметр будет редактироваться в форме настроек. Для комплексных компонентов дополнительно описывают `VARIABLE_ALIASES` и `SEF_MODE`.

## Параметры

```php
"код параметра" => [
   "PARENT" => "код группы",  // если нет — ставится ADDITIONAL_SETTINGS
   "NAME" => "название параметра на текущем языке",
   "TYPE" => "тип элемента управления, в котором будет устанавливаться параметр",
   "REFRESH" => "перегружать настройки или нет после выбора (N/Y)",
   "MULTIPLE" => "одиночное/множественное значение (N/Y)",
   "VALUES" => "массив значений для списка (TYPE = LIST)",
   "ADDITIONAL_VALUES" => "показывать поле для значений, вводимых вручную (Y/N)",
   "SIZE" => "число строк для списка (если нужен не выпадающий список)",
   "DEFAULT" => "значение по умолчанию",
   "COLS" => "ширина поля в символах",
],
```

**Параметр TYPE** может принимать значения:

- `LIST` — выпадающий список,
- `STRING` — текстовое поле ввода,
- `CHECKBOX` — переключатель да/нет,
- `CUSTOM` — кастомные элементы управления,
- `FILE` — выбор файла,
- `COLORPICKER` — выбор цвета:

  ```php
  $arComponentParameters["PARAMETERS"]["COLOR"] = [
      "PARENT" => "BASE",
      "NAME" => 'Выбор цвета',
      "TYPE" => "COLORPICKER",
      "DEFAULT" => 'FFFF00'
  ];
  ```

**Особые параметры**

- `SET_TITLE` и `CACHE_TIME` — cтандартизованные параметры компонентов, которые не требуют полного описания. `SET_TITLE` управляет заголовком страницы, а `CACHE_TIME` определяет время кеширования.
- `VARIABLE_ALIASES` — описывает переменные, которые комплексный компонент может получать из HTTP-запроса. Каждый элемент массива имеет вид:

  ```php
  "внутреннее название переменной" => [
      "NAME" => "название переменной на текущем языке",
  ];
  ```

- `SEF_MODE` — описывает шаблоны путей в режиме ЧПУ. Каждый элемент массива имеет вид:

  ```php
  "код шаблона пути" => [
      "NAME" => "название шаблона пути на текущем языке",
      "DEFAULT" => "шаблон пути по умолчанию",
      "VARIABLES" => "массив внутренних названий переменных, которые могут использоваться в шаблоне"
  ];
  ```

## Пример

**Пример использования параметра REFRESH.** Параметр `REFRESH` позволяет перегружать форму параметров после выбора значения. Это полезно, например, для фильтрации списка инфоблоков по типу.

```php
if (isset($arCurrentValues['IBLOCK_ID']) && intval($arCurrentValues['IBLOCK_ID']) > 0)
{
    $arPropList = [];
    $rsProps = CIBlockProperty::GetList([], ['IBLOCK_ID' => $arCurrentValues['IBLOCK_ID']]);

    while ($arProp = $rsProps->Fetch())
    {
        $arPropList[$arProp['ID']] = $arProp['NAME'];
    }

    $arComponentParameters['PARAMETERS']['PROP_LIST'] = [
        'NAME' => 'Список свойств',
        'TYPE' => 'LIST',
        'VALUES' => $arPropList,
    ];
}
```

## Антипаттерны

### ❌ Параметр без `PARENT`
**Почему плохо:** параметр попадёт в `ADDITIONAL_SETTINGS`, и форма настроек станет неструктурированной.
**Как надо:** явно указывать `PARENT` с кодом подходящей группы (`DATA_SOURCE` для источника данных, `VISUAL` для внешнего вида).

### ❌ `REFRESH => 'Y'` для всех параметров
**Почему плохо:** каждый выбор перезагружает всю форму настроек, редактор работает медленно.
**Как надо:** включать `REFRESH` только для параметров, от которых зависит состав других полей (например, тип инфоблока → список инфоблоков).

### ❌ Значения `TYPE` вне допустимого списка
**Почему плохо:** форма параметров не отрисует элемент управления, параметр нельзя задать.
**Как надо:** использовать `LIST`, `STRING`, `CHECKBOX`, `CUSTOM`, `FILE` или `COLORPICKER`.

## Связанные разделы

- @docs/framework/components/parameters-php.md — общая структура `.parameters.php` и группы.
- @docs/framework/components/custom-parameter-type.md — параметры `TYPE=CUSTOM`.
- @docs/advanced/localization/language-files.md — подсказки к параметрам через `_TIP`.
