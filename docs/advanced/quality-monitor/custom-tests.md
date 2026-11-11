---
title: "Собственные тесты Монитора качества"
description: "Добавление разделов и тестов через событие OnCheckListGet: описание CLASS_NAME, METHOD_NAME, ручные и автотесты, формат результата."
ai_summary: "Свои проверки добавляются через событие main OnCheckListGet, зарегистрированное addEventHandlerCompatible(). Автотест описывает CLASS_NAME и METHOD_NAME, метод возвращает STATUS, MESSAGE с PREVIEW и DETAIL. Тесты добавляют отдельными пунктами с уникальными идентификаторами."
tags: [bitrix, quality-monitor, events, custom-tests, testing]
---

# Собственные тесты Монитора качества

## Описание

Разработчик может добавить собственные разделы или тесты через событие главного модуля `OnCheckListGet`. Собственные тесты используют, когда в штатном чек-листе не хватает проверок для конкретного проекта. Например, можно проверить SEO-настройки, стиль проекта или работу бизнес-сценария под нагрузкой.

Для автоматического теста разработчик создает класс с методом проверки и указывает их в описании теста: имя класса — в `CLASS_NAME`, имя метода — в `METHOD_NAME`.

Монитор качества вызовет этот метод при запуске автотеста. Метод должен возвращать результат, сообщение для краткого отчета и, при необходимости, подробное описание. Если тест выполняется в несколько шагов, метод может возвращать промежуточный прогресс.

Обработчик события регистрируйте методом `EventManager::addEventHandlerCompatible()`. Модуль `main` вызывает событие `OnCheckListGet` классическим механизмом событий и передает обработчику текущий чек-лист аргументом.

## Параметры

- `CATEGORIES` — разделы чек-листа: `NAME`, `LINKS`.
- `POINTS` — тесты: `PARENT`, `REQUIRE` (`Y`/`N`), `AUTO` (`Y`/`N`), `CLASS_NAME`, `METHOD_NAME`, `NAME`, `DESC`, `HOWTO`.
- Результат метода: `STATUS` (bool), `MESSAGE` с `PREVIEW` и `DETAIL`.

## Пример

Код добавляет раздел `PROJECT_QC`, автоматизированный тест на наличие файла `/favicon.ico` и ручной тест для проверки доступа к тестовому окружению.

```php
<?php

use Bitrix\Main\EventManager;

EventManager::getInstance()->addEventHandlerCompatible(
    'main',
    'OnCheckListGet',
    ['ProjectQualityTests', 'onCheckListGet']
);

class ProjectQualityTests
{
    public static function onCheckListGet($arCheckList)
    {
        $checkList = [
            'CATEGORIES' => [],
            'POINTS' => [],
        ];

        $checkList['CATEGORIES']['PROJECT_QC'] = [
            'NAME' => 'Проверки проекта',
            'LINKS' => '',
        ];

        $checkList['POINTS']['PROJECT_QC_FAVICON'] = [
            'PARENT' => 'PROJECT_QC',
            'REQUIRE' => 'Y',
            'AUTO' => 'Y',
            'CLASS_NAME' => __CLASS__,
            'METHOD_NAME' => 'checkFavicon',
            'NAME' => 'Наличие favicon',
            'DESC' => 'Проверка файла /favicon.ico в корне сайта',
            'HOWTO' => 'Убедитесь, что файл /favicon.ico существует в корне сайта.',
        ];

        $checkList['POINTS']['PROJECT_QC_DEV_ACCESS'] = [
            'PARENT' => 'PROJECT_QC',
            'REQUIRE' => 'N',
            'AUTO' => 'N',
            'NAME' => 'Закрытие тестового окружения',
            'DESC' => 'Проверка ограничения доступа к тестовому окружению',
            'HOWTO' => 'Проверьте, что тестовое окружение закрыто от внешних посетителей.',
        ];

        return $checkList;
    }

    public static function checkFavicon($params)
    {
        $path = $_SERVER['DOCUMENT_ROOT'] . '/favicon.ico';

        if (file_exists($path))
        {
            return [
                'STATUS' => true,
                'MESSAGE' => [
                    'PREVIEW' => 'Файл /favicon.ico найден',
                ],
            ];
        }

        return [
            'STATUS' => false,
            'MESSAGE' => [
                'PREVIEW' => 'Файл /favicon.ico не найден',
                'DETAIL' => 'Добавьте файл favicon.ico в корень сайта.',
            ],
        ];
    }
}
```

## Антипаттерны

### ❌ Идентификатор теста, совпадающий со штатным
```php
// ПЛОХО
$checkList['POINTS']['MAIN_SECURITY'] = [ /* ... */ ];
```
**Почему плохо:** при обновлениях продукта собственный тест пересекается со штатным пунктом чек-листа и ломает его отображение.
**Как надо:** добавлять проверки отдельными тестами с уникальными идентификаторами, например с префиксом проекта `PROJECT_QC_`.

## Связанные разделы

- @docs/advanced/quality-monitor/overview.md — работа с чек-листом.
- @docs/framework/architecture/request-processing.md — события и обработчики.
