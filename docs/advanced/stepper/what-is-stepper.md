---
title: "Итератор Stepper: назначение и создание"
description: "Класс Bitrix\\Main\\Update\\Stepper для длительных операций по частям: настройка наследника, метод execute и константы продолжения."
ai_summary: "Stepper выполняет длительные операции порциями и сохраняет состояние между запусками. Свой итератор — наследник \\Bitrix\\Main\\Update\\Stepper с идентификатором модуля и методом execute(array &$option). Метод возвращает CONTINUE_EXECUTION или FINISH_EXECUTION."
tags: [bitrix, stepper, d7, background-jobs, long-operations]
---

# Итератор Stepper: назначение и создание

## Описание

Итератор выполняет длительные операции по частям и сохраняет состояние между запусками. Это позволяет обрабатывать большие объемы данных, не укладываясь в лимит времени одного запроса. Типичные задачи — миграция данных, переиндексация, массовая отправка писем и очистка кеша.

Итератор реализован в базовом классе `\Bitrix\Main\Update\Stepper`. Чтобы настроить свой итератор, создайте новый класс-наследник. Класс должен быть доступен автозагрузке модуля, иначе агент не сможет его найти.

1. Укажите идентификатор модуля.
2. Реализуйте метод `execute(array &$option)`.
3. Укажите, когда продолжить или завершить выполнение итератора с помощью констант `self::CONTINUE_EXECUTION` и `self::FINISH_EXECUTION`.

Один вызов `execute()` обрабатывает порцию элементов и увеличивает `steps` на количество обработанных элементов.

## Границы

- Покрывает: `\Bitrix\Main\Update\Stepper`, создание наследника, `$moduleId`, `execute(array &$option)`, константы `CONTINUE_EXECUTION` и `FINISH_EXECUTION`, `getTitle()`, `$deleteFile`.
- Не покрывает: запуск итератора, передачу параметров и хранение прогресса.
- Смежное — `@docs/advanced/stepper/running-stepper.md`; состояние итератора — `@docs/advanced/stepper/stepper-state.md`.

## Параметры

- `protected static $moduleId` — идентификатор модуля, к которому относится итератор.
- `execute(array &$option)` — обрабатывает одну порцию и возвращает статус выполнения.
- `getTitle()` — заголовок итератора в интерфейсе.
- `$deleteFile = true` — удаляет файл класса после завершения одноразовой задачи.

## Пример

```php
<?php
namespace MyCompany\MyModule\Stepper;

use Bitrix\Main\Update\Stepper;

class ExampleStepper extends Stepper
{
    protected static $moduleId = 'mycompany.mymodule';

    // За один запуск обработаем один шаг и увеличим счетчик прогресса.
    public function execute(array &$option)
    {
        if (empty($option))
        {
            $option['steps'] = 0; // сколько обработано
            $option['count'] = 100; // всего шагов
        }

        $option["steps"]++;

        // Используем константы для указания статуса выполнения
        return ($option['steps'] < $option['count'])
            ? self::CONTINUE_EXECUTION
            : self::FINISH_EXECUTION;
    }

    // Переопределяем метод для отображения своего заголовка
    public static function getTitle()
    {
        return 'Пример обработки';
    }
}
```

Переопределяйте заголовок методом `getTitle()`, если нужно показывать свое название в интерфейсе.

Для одноразовых задач в класс можно добавить свойство `$deleteFile` со значением `true`. После завершения работы система удалит файл класса.

```php
protected $deleteFile = true;
```

## Чек-лист

- [ ] Класс-итератор наследует `\Bitrix\Main\Update\Stepper`?
- [ ] Указан `protected static $moduleId` с идентификатором модуля?
- [ ] `execute()` возвращает `CONTINUE_EXECUTION` или `FINISH_EXECUTION`?
- [ ] Класс доступен автозагрузке модуля?
- [ ] Для одноразовой задачи задано `$deleteFile = true`?

## Связанные разделы

- @docs/advanced/stepper/running-stepper.md — запуск итератора и передача параметров.
- @docs/advanced/stepper/stepper-state.md — хранение прогресса между запусками.
