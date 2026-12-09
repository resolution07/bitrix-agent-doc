---
title: "Автоваринг аргументов контроллера"
description: "Встроенный автоваринг CurrentUser, JsonPayload, PageNavigation, правила ExactParameter для собственных классов и получение сервиса из ServiceLocator."
ai_summary: "Автоваринг автоматически создает объект и подставляет его в аргумент действия. Встроены CurrentUser, JsonPayload и PageNavigation. Для своих классов добавляют ExactParameter в getAutoWiredParameters() или регистрируют сервис в ServiceLocator."
tags: [bitrix, controllers, autowiring, service-locator, di]
---

# Автоваринг аргументов контроллера

## Описание

Автоваринг автоматически создает или получает объект и подставляет его в аргумент действия контроллера.

Bitrix Framework поддерживает встроенный автоваринг для `CurrentUser`, `JsonPayload` и `PageNavigation`. Для собственных классов добавьте правило в `getAutoWiredParameters()` или зарегистрируйте сервис в `Bitrix\Main\DI\ServiceLocator`.

`ExactParameter` использует строгое имя аргумента. В конструктор передаются класс, имя параметра и замыкание-фабрика, которое получает имя класса и значение параметра из запроса. Замыкание может вернуть `null`, если объект создать нельзя. В этом случае система вернет ошибку `Could not construct parameter {iblock}`.

Для валидации параметров используйте `Bitrix\Main\Validation\Engine\AutoWire\ValidationParameter`.

Если объект нельзя получить с помощью встроенного автоваринга или правила `getAutoWiredParameters()`, система пробует получить его из `Bitrix\Main\DI\ServiceLocator`. Если класс не зарегистрирован в контейнере, система создаст его напрямую. Для управления жизненным циклом зарегистрируйте сервис в DI.

У каждого контроллера свой метод `getAutoWiredParameters()`. Не объединяйте правила двух контроллеров в одном методе.

## Границы

- Покрывает: автоваринг аргументов действия — `CurrentUser`, `JsonPayload`, `PageNavigation`, `ExactParameter`, `ValidationParameter`, `getAutoWiredParameters()`.
- Не покрывает: валидацию DTO атрибутами и правила связывания аргументов с полями запроса.
- Смежное — `@docs/framework/controllers/request-dto.md`, `@docs/framework/service-locator/overview.md`.

## Как выбрать

- Нужен готовый объект из параметров запроса — правило `ExactParameter` в `getAutoWiredParameters()`.
- Нужна валидация входных данных — `ValidationParameter` с DTO.
- Класс уже зарегистрирован в DI — получайте его через `ServiceLocator`.
- Класс нигде не зарегистрирован — система создаст его напрямую, без управления жизненным циклом.

## Параметры

- `ExactParameter($className, $parameterName, $factory)` — правило по строгому имени аргумента.
- `ValidationParameter($className, $factory)` — правило с валидацией DTO.
- `getAutoWiredParameters(): array` — список правил контроллера.
- `ServiceLocator::getInstance()->get($class)` — резервный способ получения объекта.

## Пример

```php
public function getAutoWiredParameters(): array
{
    return [
        new ExactParameter(
            IblockData::class,
            'iblock',
            static function (string $className, int $id): ?IblockData
            {
                if (!Loader::includeModule('iblock'))
                {
                    return null;
                }

                $row = IblockTable::getRow([
                    'select' => ['ID', 'NAME', 'IBLOCK_TYPE_ID'],
                    'filter' => ['=ID' => $id],
                ]);

                if (!$row)
                {
                    return null;
                }

                return new IblockData(
                    (int)$row['ID'],
                    (string)$row['NAME'],
                    (string)$row['IBLOCK_TYPE_ID'],
                );
            }
        ),
    ];
}

public function autowireAction(IblockData $iblock): array
{
    return [
        'id' => $iblock->id,
        'name' => $iblock->name,
        'type' => $iblock->type,
    ];
}
```

## Антипаттерны

### ❌ Создание объекта вручную внутри действия
**Почему плохо:** код разбора запроса и загрузки данных дублируется в каждом действии, а ошибки обрабатываются вручную.
**Как надо:** описывать правило в `getAutoWiredParameters()` и принимать готовый объект аргументом.

### ❌ Возврат `null` из фабрики без объяснения причины
**Почему плохо:** клиент получает общую ошибку `Could not construct parameter`, и причину невозможно понять.
**Как надо:** проверять данные внутри фабрики и добавлять понятные ошибки в действии либо валидировать DTO заранее.

## Чек-лист

- [ ] Правило добавлено в `getAutoWiredParameters()` этого контроллера, а не чужого?
- [ ] Имя параметра в `ExactParameter` совпадает с именем аргумента действия?
- [ ] Фабрика возвращает `null` только когда объект действительно создать нельзя?
- [ ] Для собственного класса выбрано правило автоваринга или регистрация в `ServiceLocator`?
- [ ] Клиент поймет ошибку `Could not construct parameter`?

## Связанные разделы

- @docs/framework/controllers/request-dto.md — DTO с валидацией.
- @docs/framework/service-locator/overview.md — Service Locator и Autowire.
- @docs/framework/controllers/request-parameters.md — встроенные аргументы действия.
