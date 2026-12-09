---
title: "Запуск итератора и отображение прогресса"
description: "Запуск Stepper через bind и bindClass, передача параметров через withArguments и вывод прогресса элементом Градусник."
ai_summary: "Итератор запускается как отложенный агент и выполняется при запросах к сайту не чаще раза в секунду. bind() создает агента для текущего класса, bindClass() — для указанного класса и модуля. Параметры передаются через withArguments и читаются методом getOuterParams()."
tags: [bitrix, stepper, agents, progress, d7]
---

# Запуск итератора и отображение прогресса

## Описание

Итератор запускается как отложенный агент. Система выполняет его при каждом запросе к сайту, но не чаще одного раза в секунду.

Для создания агента можно использовать один из двух методов.

1. `bind($delay, $withArguments)` — создает агента для текущего класса. Используйте, когда модуль уже загружен, например, в обработчике события или в компоненте.
2. `bindClass($className, $moduleId, $delay, $withArguments)` — создает агента для указанного класса и модуля. Используйте в файлах установки модуля или когда модуль может быть не загружен.

## Границы

- Покрывает: запуск итератора как отложенного агента, `bind()`, `bindClass()`, `$delay`, `$withArguments`, `getOuterParams()` и вывод прогресса через `getHtml()`.
- Не покрывает: устройство класса-итератора и сохранение состояния между запусками.
- Смежное — `@docs/advanced/stepper/what-is-stepper.md`; массив `$option` — `@docs/advanced/stepper/stepper-state.md`.

## Как выбрать

- Модуль уже загружен, запуск из обработчика или компонента — используйте `bind()`.
- Запуск в файлах установки модуля или модуль может быть не загружен — используйте `bindClass()`.

## Параметры

- `$delay` — задержка в секундах перед первым запуском. Значение по умолчанию — `300`.
- `$withArguments` — массив параметров для передачи в итератор.
- `$className` — полное имя класса итератора.
- `$moduleId` — идентификатор модуля, к которому привязан итератор.

## Пример

Запуск через `bind()`:

```php
// Запустить через 120 секунд
if (\Bitrix\Main\Loader::includeModule('mycompany.mymodule'))
{
    \MyCompany\MyModule\Stepper\ExampleStepper::bind(120);
}
```

Запуск через `bindClass()`:

```php
\Bitrix\Main\Update\Stepper::bindClass(
    'MyCompany\MyModule\Stepper\ExampleStepper',
    'mycompany.mymodule',
    60
);
```

Передача параметров:

```php
// Запуск с параметрами
\Bitrix\Main\Update\Stepper::bindClass(
    'MyCompany\MyModule\Stepper\DataProcessor',
    'mycompany.mymodule',
    120,
    [
        'category_id' => 5,
        'action' => 'export',
        'limit' => 1000,
    ]
);
```

Получить параметры можно методом `getOuterParams()`:

```php
// Получение параметров в итераторе
public function execute(array &$option)
{
    $params = $this->getOuterParams();

    $categoryId = (int)($params['category_id'] ?? 0);
    $action = $params['action'] ?? '';

    // Используем параметры в логике
}
```

Передавайте параметры через `$withArguments`, если хотите запускать один и тот же Stepper с разными входными данными. В массиве используйте простые типы: строку или целое число.

## Отображение прогресса

Прогресс выполнения итераторов отображается с помощью элемента *Градусник*. Он показывает соотношение пройденных шагов к общему количеству шагов.

Конкретный итератор:

```php
echo \MyCompany\MyModule\Stepper\ExampleStepper::getHtml();
```

Все итераторы модуля:

```php
echo \Bitrix\Main\Update\Stepper::getHtml(
    'mycompany.mymodule',
    'Обработка данных модуля'
);
```

Выборочные итераторы:

```php
echo \Bitrix\Main\Update\Stepper::getHtml([
    'mycompany.mymodule' => [
        'MyCompany\MyModule\Stepper\DataMigrator',
        'MyCompany\MyModule\Stepper\CacheClear',
    ],
    'iblock' => [
        'Bitrix\Iblock\Stepper\SomeProcessor',
    ],
], 'Фоновая обработка');
```

*Градусник* опрашивает сервер о состоянии каждые пять минут, когда отображается на странице.

## Чек-лист

- [ ] Выбран `bind()` для загруженного модуля и `bindClass()` для установки?
- [ ] Значение `$delay` задано осознанно, а не оставлено по умолчанию 300 секунд?
- [ ] Параметры переданы через `$withArguments` простыми типами?
- [ ] В `execute()` параметры получены методом `getOuterParams()`?
- [ ] Прогресс выводится через `getHtml()` конкретного итератора, модуля или списка?

## Связанные разделы

- @docs/advanced/stepper/what-is-stepper.md — создание класса-итератора.
- @docs/advanced/stepper/stepper-state.md — массив `$option` и сохранение прогресса.
- @docs/framework/architecture/request-processing.md — обработка запросов и агенты.
