---
title: "Перенос зависимости Pull в собственный модуль"
description: "Регистрация OnGetDependentModule в установщике модуля, значения PUBLIC_SECTION и ADMIN_SECTION и удаление зависимости."
ai_summary: "В модуле обработчик зависимости регистрируют через RegisterModuleDependences при установке и удаляют через UnRegisterModuleDependences. USE задает PUBLIC_SECTION и ADMIN_SECTION. Значения не дают прав на отчет или страницу."
tags: [bitrix, pull, module, dependency, installation, admin]
---

# Перенос зависимости Pull в собственный модуль

## Описание

Для учебного запуска отдельный модуль не нужен. При переносе проверенного примера в приложение зарегистрируйте постоянную зависимость в установщике модуля. Класс обработчика должен быть доступен после `Loader::includeModule()` и автозагрузки по namespace.

Добавьте класс обработчика в код модуля и зарегистрируйте его при установке. При удалении модуля удалите ту же зависимость. Вызовы `RegisterModuleDependences` и `UnRegisterModuleDependences` размещайте в установщике и деинсталляторе: зависимость регистрируют и удаляют вместе с модулем, а не при каждом показе компонента.

Если интерфейс работает и в административной части, укажите оба значения `USE`: `PUBLIC_SECTION` разрешает Pull в публичном разделе, `ADMIN_SECTION` — в административном. Эти значения не предоставляют пользователю права на отчет или страницу раздела. В административном разделе подключайте клиент на странице со штатными прологом и эпилогом и отдельно проверяйте права. Публичный пример не становится страницей административного раздела от добавления `ADMIN_SECTION`.

После перехода на постоянную регистрацию уберите учебный обработчик из `init.php`. В рабочем приложении замените файловое хранилище и списки пользователей на данные модуля, а ручной запуск CLI — на выбранный механизм фоновой обработки.

## Границы

- Покрывает: регистрацию `OnGetDependentModule` в установщике модуля, `UnRegisterModuleDependences` и значения `USE` — `PUBLIC_SECTION`, `ADMIN_SECTION`.
- Не покрывает: подключение клиента на странице и проверку примера перед переносом.
- Проверка перед переносом — `@docs/modules/pull/background-operation/verification.md`; подключение клиента — `@docs/modules/pull/javascript-client/connect.md`.

## Как выбрать

- Пример запускают один раз для проверки — обработчик оставляют в `init.php`.
- Код переносят в приложение — зависимость регистрируют в установщике и удаляют в деинсталляторе.
- Интерфейс работает только в публичной части — `USE` содержит `PUBLIC_SECTION`.
- Нужны и публичная, и административная части — `USE` содержит оба значения.

## Параметры

- `RegisterModuleDependences('pull', 'OnGetDependentModule', ...)` — регистрация.
- `UnRegisterModuleDependences(...)` — удаление.
- `MODULE_ID` — идентификатор модуля.
- `USE` — `PUBLIC_SECTION`, `ADMIN_SECTION`.

## Пример

```php
class ExampleReportsPullSchema
{
    public static function onGetDependentModule()
    {
        return [
            'MODULE_ID' => 'example.reports',
            'USE' => ['PUBLIC_SECTION'],
        ];
    }
}
```

```php
RegisterModuleDependences(
    'pull',
    'OnGetDependentModule',
    'example.reports',
    'ExampleReportsPullSchema',
    'onGetDependentModule'
);
```

```php
UnRegisterModuleDependences(
    'pull',
    'OnGetDependentModule',
    'example.reports',
    'ExampleReportsPullSchema',
    'onGetDependentModule'
);
```

```php
'USE' => ['PUBLIC_SECTION', 'ADMIN_SECTION'],
```

## Антипаттерны

### ❌ Регистрация зависимости при каждом показе компонента
```php
// ПЛОХО: зависимость добавляется многократно
RegisterModuleDependences('pull', 'OnGetDependentModule', ...);
$APPLICATION->IncludeComponent('example:report.wait');
```
**Почему плохо:** зависимость должна существовать вместе с модулем, а не зависеть от рендера страницы.
**Как надо:** регистрировать в установщике и удалять в деинсталляторе.

### ❌ Использование `ADMIN_SECTION` как проверки прав
**Почему плохо:** значение разрешает Pull в разделе, но не дает доступа к странице или отчету.
**Как надо:** отдельно проверять права и подключать клиент на странице со штатным эпилогом.

### ❌ Забытая учебная зависимость в `init.php`
**Почему плохо:** после переноса остаются два обработчика, и поведение зависит от порядка регистрации.
**Как надо:** удалить учебный обработчик после перехода на модуль.

## Чек-лист

- [ ] `RegisterModuleDependences` вызывается в установщике, а не при показе компонента?
- [ ] `UnRegisterModuleDependences` удаляет ту же зависимость при удалении модуля?
- [ ] Класс обработчика доступен после `Loader::includeModule()` и автозагрузки?
- [ ] `ADMIN_SECTION` не используется как замена проверки прав?
- [ ] Учебный обработчик удален из `init.php` после переноса?

## Связанные разделы

- @docs/modules/pull/background-operation/verification.md — проверка перед переносом.
- @docs/modules/pull/javascript-client/connect.md — объявление зависимости в публичной части.
