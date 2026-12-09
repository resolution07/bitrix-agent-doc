---
title: "Активный шаблон страницы"
description: "Активный шаблон страницы с мастером создания: структура папки, методы GetDescription, GetFormHtml и GetContent, языковые файлы и проверка работы."
ai_summary: "Активный шаблон запрашивает у контент-менеджера параметры и формирует содержимое с их учетом. В папке обязателен template.php с классом, который реализует GetDescription(), GetFormHtml() и GetContent(); в конце создается $pageTemplate. Подключение сводится к созданию папки и файла, названия задают через языковые файлы."
tags: [bitrix, page-templates, active-template, wizard, getformhtml]
---

# Активный шаблон страницы

## Описание

Активный шаблон при создании страницы запрашивает дополнительные данные у контент-менеджера и использует их для настройки структуры или содержимого страницы.

Готовый пример — шаблон `bootstrap` из шаблона сайта `eshop_bootstrap_v4` (ставится мастером интернет-магазина). Он называется *Шаблоны сеток страницы* и предлагает выбрать вариант сетки. В чистой установке папки может не быть до запуска мастера. Второй пример — `forum` в `/bitrix/templates/.default/page_templates/forum`.

Структура папки активного шаблона: обязательный `template.php` с логикой, дополнительные папки `/lang` с языковыми файлами и `/images` с изображениями. Чтобы добавить шаблон в меню, достаточно создать папку и файл шаблона — редактировать вспомогательные файлы не нужно.

## Границы

- Покрывает: активный шаблон с мастером создания, `template.php`, методы `GetDescription()`, `GetFormHtml()`, `GetContent()`, переменную `$pageTemplate`, языковые файлы.
- Не покрывает: пассивные шаблоны и файл `.content.php`, общее размещение шаблонов страниц.
- Смежное — `@docs/cms-basics/page-templates/passive-template.md`, `@docs/cms-basics/page-templates/overview.md`.

## Как выбрать

- Содержимое зависит от ответов контент-менеджера — активный шаблон с мастером.
- Содержимое готово заранее — пассивный шаблон без мастера.

## Пример

Класс шаблона описывает название, шаг мастера и итоговый контент. Фрагмент `template.php`:

```php
<?php
use Bitrix\Main\Localization\Loc;

if(!defined("B_PROLOG_INCLUDED") || B_PROLOG_INCLUDED !== true) die();

CPageTemplate::IncludeLangFile(__FILE__);

class CMyNewPageTemplate
{
    function GetDescription()
    {
        return [
            'name' => Loc::getMessage('bt_wizard_name'),
            'description' => Loc::getMessage('bt_wizard_title'),
        ];
    }
```

Итоговое содержимое всегда оборачивается в вызовы шапки и подвала:

```php
    // Формируем готовый шаблон
        $s = '<?php require($_SERVER["DOCUMENT_ROOT"]."/bitrix/header.php");?>';
        $s.= $myNewHtml;
        $s.= '<?php require($_SERVER["DOCUMENT_ROOT"]."/bitrix/footer.php");?>';
        return $s;
    }
}

$pageTemplate = new CMyNewPageTemplate;
?>
```

Языковые сообщения для шаблона `bootstrap` лежат в `page_templates/bootstrap/lang/ru/template.php`:

```php
<?php
$MESS['bt_wizard_name'] = "Шаблоны сеток страницы";
$MESS['bt_wizard_title'] = "Раздел с шаблоном сетки";
$MESS['BT_TYPE'] = "Выберите вариант шаблона сетки страницы";
$MESS['BT_COL_1'] = "Одна колонка";
?>
```

## Антипаттерны

### ❌ Названия и подписи прямо в template.php
**Почему плохо:** мастер создания страницы показывает строки на одном языке, а перевод приходится править в коде.
**Как надо:** вызывать `CPageTemplate::IncludeLangFile(__FILE__)` и задавать подписи через `Loc::getMessage()` с файлами в папке `lang/<язык>/template.php`.

### ❌ Использование $_POST без проверки выбранного варианта
**Почему плохо:** при создании страницы без прохождения шага мастера ключи `$_POST` отсутствуют, и содержимое формируется некорректно.
**Как надо:** проверять `isset($_POST['BT_COL_1'])` перед разбором значения, как в примере.

### ❌ Возврат контента без header.php и footer.php
**Почему плохо:** активный шаблон формирует полный файл страницы. Без обязательных вызовов страница не соберется.
**Как надо:** оборачивать сгенерированный HTML в вызовы `/bitrix/header.php` и `/bitrix/footer.php`.

## Чек-лист

- [ ] В папке шаблона есть `template.php` с классом и переменной `$pageTemplate`?
- [ ] Подписи заданы через `Loc::getMessage()` и файл `lang/<язык>/template.php`?
- [ ] Перед разбором `$_POST` проверяется наличие ключа?
- [ ] Сгенерированный HTML обернут в `header.php` и `footer.php`?
- [ ] Используется `CPageTemplate::IncludeLangFile(__FILE__)`?

## Связанные разделы

- @docs/cms-basics/page-templates/passive-template.md — пассивный шаблон.
- @docs/cms-basics/page-templates/overview.md — размещение шаблонов страниц.
- @docs/advanced/localization/language-files.md — языковые файлы.
