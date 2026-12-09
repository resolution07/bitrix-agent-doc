---
title: "Класс компонента и шаблон"
description: "Логика компонента в class.php: executeComponent, кеширование результата, initResult и вывод через includeComponentTemplate, шаблон template.php и экранирование."
ai_summary: "class.php содержит executeComponent(), который кеширует результат через startResultCache и выводит шаблон. Данные готовит приватный метод initResult(), выборка идет через UserTable. Шаблон template.php выводит $arResult и обязан экранировать строки через htmlspecialcharsbx."
tags: [bitrix, get-started, components, class-php, template, xss]
---

# Класс компонента и шаблон

## Описание

Файл `class.php` — основной файл логики компонента. Метод базового класса `executeComponent()` выполняет компонент и кеширует результат. В примере он вызывает вспомогательный приватный метод `initResult()`, который получает данные пользователя. Этот метод не входит в API `CBitrixComponent`, его нужно создать в классе компонента.

Шаблон `/templates/.default/template.php` определяет внешний вид компонента. Данные из `$arResult` отображают имя, email пользователя и аватар при наличии. Значения массива `$arResult` автоматически не экранируются: перед выводом строковых значений в HTML применяйте функцию `htmlspecialcharsbx`, чтобы предотвратить XSS и HTML-инъекции.

## Границы

- Покрывает: `class.php` с `executeComponent()`, `onPrepareComponentParams()`, `startResultCache()`, `abortResultCache()`, `includeComponentTemplate()` и `template.php`.
- Не покрывает: структуру и параметры компонента и размещение на странице.
- Смежное — `@docs/get-started/components/structure-and-description.md`; `@docs/framework/components/component-conventions.md`.

## Как выбрать

- Языковые фразы в `class.php` — `Loc::loadMessages(__FILE__)`; в шаблоне — ядро загружает файл само.
- Сырое значение — экранировать `htmlspecialcharsbx()` в шаблоне; подготовленное или `*_HTML` — выводить как есть.
- Подготовка и сортировка — в `result_modifier.php`; вывод — в `template.php`.

## Параметры

- `onPrepareComponentParams($arParams)` — подготавливает входные параметры и задает значения по умолчанию.
- `executeComponent()` — точка входа компонента.
- `startResultCache()` — проверяет кеш и начинает его создание.
- `abortResultCache()` — отменяет кеширование, если данных нет.
- `includeComponentTemplate()` — подключает шаблон.
- `ShowError($message)` — выводит сообщение об ошибке.

Если класс использует `Loc::getMessage()`, после проверки `B_PROLOG_INCLUDED` добавляют `Loc::loadMessages(__FILE__)`. Ядро для `class.php` ищет `lang/<lang>/component.php`, а не `lang/<lang>/class.php`, поэтому класс загружает свой языковой файл сам.

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

use Bitrix\Main\Localization\Loc;

Loc::loadMessages(__FILE__);

class UserCardComponent extends CBitrixComponent
{
}
```

Подробнее — в статье `@docs/framework/components/component-language-files.md`.

## Пример

Класс компонента:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

class UserCardComponent extends CBitrixComponent
{
    public function onPrepareComponentParams($arParams)
    {
        $arParams['USER_ID'] ??= 0;
        $arParams['SHOW_EMAIL'] ??= 'Y';

        return $arParams;
    }

    public function executeComponent()
    {
        // Кешируем результат, чтобы не делать постоянные запросы к базе
        if ($this->startResultCache())
        {
            $this->initResult();

            // Если ничего не найдено, отменяем кеширование
            if (empty($this->arResult))
            {
                $this->abortResultCache();
                ShowError('Пользователь не найден');

                return;
            }

            $this->includeComponentTemplate();
        }
    }

    private function initResult(): void
    {
        $userId = (int)$this->arParams['USER_ID'];
        if ($userId < 1)
        {
            return;
        }

        $user = \Bitrix\Main\UserTable::query()
            ->setSelect([
                'NAME',
                'EMAIL',
                'PERSONAL_PHOTO',
            ])
            ->where('ID', $userId)
            ->fetch()
        ;

        if (empty($user))
        {
            return;
        }

        $this->arResult = [
            'NAME' => $user['NAME'],
            'EMAIL' => $user['EMAIL'],
        ];

        // Получаем путь до аватара, если он указан
        if (!empty($user['PERSONAL_PHOTO']))
        {
            $this->arResult['PERSONAL_PHOTO_SRC'] = \CFile::GetPath($user['PERSONAL_PHOTO']);
        }
    }
}
```

Шаблон вывода:

```php
<?php

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

use Bitrix\Main\Localization\Loc;

/**
 * @var array $arParams
 * @var array $arResult
 * @var CMain $APPLICATION
 * @var CBitrixComponent $component
 * @var CBitrixComponentTemplate $this
 */

?>
<div class="my-user-card">
    <?php if (isset($arResult['PERSONAL_PHOTO_SRC'])): ?>
    <div class="my-user-card__avatar">
        <img
            class="js-my-user-card-avatar-show-in-new-page"
            src="<?= htmlspecialcharsbx($arResult['PERSONAL_PHOTO_SRC']) ?>"
            alt="<?= htmlspecialcharsbx($arResult['NAME']) ?>"
        >
    </div>
    <?php endif; ?>

    <div class="my-user-card__info">
        <h2 class="my-user-card__name">
            <?= htmlspecialcharsbx($arResult['NAME']) ?>
        </h2>
        <?php if ($arParams['SHOW_EMAIL'] === 'Y'): ?>
            <p class="my-user-card__email">
                <span><?= Loc::getMessage('USER_CARD_EMAIL_LABEL') ?></span>
                <span><?= htmlspecialcharsbx($arResult['EMAIL']) ?></span>
            </p>
        <?php endif; ?>
    </div>
</div>
```

Файл `script.js` открывает фотографию в новом окне при клике на аватар, `style.css` содержит стили карточки, а `/templates/.default/lang/ru/template.php` — переводы текстов из шаблона.

`template.php` не вызывает `Loc::loadMessages()`: ядро загружает `lang/<lang>/template.php` автоматически. Данные выводят напрямую из `$arResult`, без переменных-переименований. Локальные переменные оставляют только для счётчиков, буферов и вычисляемых значений.

```php
<?php
$MESS['USER_CARD_EMAIL_LABEL'] = 'E-mail:';
```

## Антипаттерны

### ❌ Вывод сырых данных `$arResult` без экранирования
```php
<!-- ПЛОХО -->
<h2><?= $arResult['NAME'] ?></h2>
```
**Почему плохо:** если компонент не подготовил значение, оно выводится без экранирования, и имя пользователя с HTML-тегами вызовет XSS или HTML-инъекцию.
**Как надо:** проверять контракт компонента. Сырое значение экранировать прямо в шаблоне через `htmlspecialcharsbx($arResult['NAME'])`. Не создавать экранированные копии в `result_modifier.php` или `class.php` только ради вывода. Уже подготовленные или `*_HTML` значения выводить как есть.

### ❌ Двойное экранирование подготовленных данных
```php
<!-- ПЛОХО, если FORM_TITLE уже экранирован компонентом -->
<?= htmlspecialcharsbx($arResult['FORM_TITLE']) ?>
```
**Почему плохо:** значение экранируется второй раз, и `&` превращается в `&amp;amp;`.
**Как надо:** если компонент уже подготовил HTML или экранировал значение, выводить его без `htmlspecialcharsbx()`.

### ❌ Бизнес-логика в `template.php`
**Почему плохо:** шаблон отвечает за представление; запросы к базе и вычисления в нем дублируются при каждом рендере и мешают кешированию.
**Как надо:** готовить данные в `class.php` и передавать их в `$arResult`.

### ❌ Переменные-переименования в `template.php`
```php
<?php
$name = $arResult['NAME'];
?>
<h2><?= htmlspecialcharsbx($name) ?></h2>
```
**Почему плохо:** переменная создана только для переименования ключа, память расходуется впустую, источник данных неочевиден.
**Как надо:** выводить `htmlspecialcharsbx($arResult['NAME'])` напрямую. Локальные переменные оставлять только для счётчиков, буферов и вычисляемых значений.

### ❌ Статические функции и замыкания в `template.php`
```php
<?php
$renderName = static function (string $name): string {
    return '<h2>' . htmlspecialcharsbx($name) . '</h2>';
};

$errors = array_map(static fn($message) => trim($message), $errors);
?>
```
**Почему плохо:** `static function` и `static fn` — замыкания. Они скрывают разметку и подготовку данных, выбиваются из стиля шаблона и усложняют чтение. Запрет действует не только на функции вывода, но и на callback-и, сортировку, `array_map` и подготовку.

**Как надо:** подготовку и сортировку выполнять в `result_modifier.php`, а в `template.php` — только выводить данные. Для callback-ов ядра использовать именованные callable-массивы, например `[$APPLICATION, 'SetPageProperty']`.

## Чек-лист

- [ ] В начале `class.php` и `template.php` есть проверка `B_PROLOG_INCLUDED` и `die()`?
- [ ] Сырые данные экранируются через `htmlspecialcharsbx()` в шаблоне?
- [ ] Подготовленные и `*_HTML` значения не экранируются повторно?
- [ ] Бизнес-логика отсутствует в `template.php`?
- [ ] `Loc::loadMessages()` вызывается только в `class.php`, а не в шаблоне?
- [ ] В `template.php` нет переменных-переименований и замыканий?

## Связанные разделы

- @docs/framework/components/component-conventions.md — единые правила проектирования компонента.
- @docs/framework/components/component-inheritance.md — наследование компонентов.
- @docs/framework/components/component-language-files.md — языковые файлы компонента.
- @docs/get-started/components/structure-and-description.md — файлы и параметры компонента.
- @docs/get-started/components/add-to-page.md — размещение на странице.
- @docs/framework/components/component-structure.md — шаблоны компонентов.
