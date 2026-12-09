---
title: "Жизненный цикл контроллера"
description: "Последовательность вызовов при выполнении действия контроллера: init, prepareParams, события onBeforeAction и onAfterAction, finalizeResponse."
ai_summary: "При вызове действия создается контроллер и объект действия, затем идут init(), prepareParams(), processBeforeAction(), событие onBeforeAction, сам метод действия, onAfterAction, processAfterAction(), формирование ответа и finalizeResponse()."
tags: [bitrix, d7, controllers, lifecycle, events]
---

# Жизненный цикл контроллера

## Описание

При вызове действия система выполняет фиксированную последовательность шагов. Понимание этой последовательности нужно, чтобы правильно выбрать точку расширения: подготовить данные, проверить права, изменить результат или ответ.

Порядок шагов:

1. Создает экземпляр конкретного контроллера.
2. Вызывает `Controller::init()`.
3. Создает объект действия по имени `*Action`.
4. Выполняет `Controller::prepareParams()`.
5. Выполняет `Controller::processBeforeAction($action)`.
6. Вызывает событие `onBeforeAction`. Обработчик может отменить выполнение.
7. Вызывает метод действия `actionNameAction(...)`.
8. Вызывает событие `onAfterAction`.
9. Выполняет `Controller::processAfterAction($action, $result)`.
10. Формирует ответ.
11. Выполняет `Controller::finalizeResponse($response)`.
12. Отправляет ответ пользователю.

При необходимости переопределите методы `init()`, `processBeforeAction()`, `processAfterAction()` и `finalizeResponse()`. Метод `init()` удобен для инициализации зависимостей контроллера: например, получения сервиса валидации из Service Locator. Если собственной логики в `init()` нет, сгенерированный метод можно удалить.

События `onBeforeAction` и `onAfterAction` — основа префильтров и постфильтров. Префильтр может вернуть ошибку и остановить действие, постфильтр — подменить результат.

## Границы

- Покрывает: последовательность вызовов при выполнении действия — `init()`, `prepareParams()`, `processBeforeAction()`, `onBeforeAction`, метод действия, `onAfterAction`, `finalizeResponse()`.
- Не покрывает: назначение контроллера и выбор точки входа, состав и подключение фильтров.
- Смежное — `@docs/framework/filters/filters-overview.md`, `@docs/framework/controllers/autowiring.md`.

## Как выбрать

- Нужна подмена готового ответа — `finalizeResponse()` или постфильтр `onAfterAction`.
- Нужна проверка до действия — `processBeforeAction()` или префильтр `onBeforeAction`.
- Нужна зависимость в контроллере — `init()` или автоваринг в аргументе действия.

## Параметры

- `init()` — инициализация контроллера до создания действия.
- `prepareParams()` — подготовка параметров действия.
- `processBeforeAction($action)` — логика до выполнения действия.
- `processAfterAction($action, $result)` — обработка результата действия.
- `finalizeResponse($response)` — последняя правка ответа перед отправкой.

## Пример

```php
use Bitrix\Main\DI\ServiceLocator;
use Bitrix\Main\Validation\ValidationService;

final class Iblock extends Controller
{
    private ValidationService $validation;

    public function init(): void
    {
        parent::init();

        $this->validation = ServiceLocator::getInstance()->get('main.validation.service');
    }
}
```

## Антипаттерны

### ❌ Изменение ответа в `processAfterAction()`
**Почему плохо:** после этого шага ответ еще формируется и может быть перезаписан стандартной оберткой JSON.
**Как надо:** для подмены готового ответа использовать `finalizeResponse()` или постфильтр с `onAfterAction`.

### ❌ Тяжелая инициализация в `init()` без необходимости
**Почему плохо:** `init()` выполняется при любом действии, включая те, которым зависимость не нужна.
**Как надо:** получать зависимость лениво или в конструкторе действия через автоваринг.

## Чек-лист

- [ ] Ответ изменяется в `finalizeResponse()` или `onAfterAction`, а не в `processAfterAction()`?
- [ ] `init()` не выполняет тяжелую работу для действий, которым зависимость не нужна?
- [ ] Префильтр останавливает действие через ошибку, а не подменой результата?
- [ ] Переопределенный `init()` вызывает `parent::init()`?
- [ ] Логика инициализации зависимостей не дублируется в каждом действии?

## Связанные разделы

- @docs/framework/controllers/controller-basics.md — устройство контроллера.
- @docs/framework/filters/filters-overview.md — префильтры и постфильтры.
- @docs/framework/controllers/autowiring.md — передача зависимостей в действие.
