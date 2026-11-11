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

## Параметры

- `onPrepareComponentParams($arParams)` — подготавливает входные параметры и задает значения по умолчанию.
- `executeComponent()` — точка входа компонента.
- `startResultCache()` — проверяет кеш и начинает его создание.
- `abortResultCache()` — отменяет кеширование, если данных нет.
- `includeComponentTemplate()` — подключает шаблон.
- `ShowError($message)` — выводит сообщение об ошибке.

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
use Bitrix\Main\Localization\Loc;

if (!defined('B_PROLOG_INCLUDED') || B_PROLOG_INCLUDED !== true) die();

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

```php
<?php
$MESS['USER_CARD_EMAIL_LABEL'] = 'E-mail:';
```

## Антипаттерны

### ❌ Вывод `$arResult` без экранирования
```php
<!-- ПЛОХО -->
<h2><?= $arResult['NAME'] ?></h2>
```
**Почему плохо:** значения `$arResult` автоматически не экранируются, поэтому имя пользователя с HTML-тегами вызовет XSS или HTML-инъекцию.
**Как надо:** выводить через `htmlspecialcharsbx($arResult['NAME'])`.

### ❌ Бизнес-логика в `template.php`
**Почему плохо:** шаблон отвечает за представление; запросы к базе и вычисления в нем дублируются при каждом рендере и мешают кешированию.
**Как надо:** готовить данные в `class.php` и передавать их в `$arResult`.

## Связанные разделы

- @docs/get-started/components/structure-and-description.md — файлы и параметры компонента.
- @docs/get-started/components/add-to-page.md — размещение на странице.
- @docs/framework/components/component-structure.md — шаблоны компонентов.
