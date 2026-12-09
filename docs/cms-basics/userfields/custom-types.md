---
title: "Собственный тип пользовательского поля"
description: "Как создать тип поля в главном модуле: класс наследника BaseType, регистрация через OnUserTypeBuildList, компонент main.field.* и шаблоны режимов отрисовки."
ai_summary: "Тип поля — класс, наследующий BaseType или готовый тип, с константами USER_TYPE_ID и RENDER_COMPONENT. Класс регистрируют автозагрузкой и обработчиком OnUserTypeBuildList через addEventHandlerCompatible. Компонент отрисовки наследует BaseUfComponent и получает шаблоны по режимам: main.view, main.edit, main.edit_form, main.admin_settings и другие."
tags: [bitrix, userfields, custom-type, basetype, render-component]
---

# Собственный тип пользовательского поля

## Описание

Главный модуль связывает тип пользовательского поля с PHP-классом и компонентом отрисовки. Тип задает идентификатор, базовый тип, настройки и способ хранения, а компонент `main.field.*` формирует HTML для просмотра, редактирования, фильтра и формы настройки. Механизм нужен, когда стандартных типов недостаточно.

Класс типа наследует `Bitrix\Main\UserField\Types\BaseType` или один из готовых типов. Родительский класс формирует часть описания для менеджера, наследник задает код типа, базовый тип и компонент.

Чтобы главный модуль нашел класс, зарегистрируйте его в автозагрузке: для файлов вне модулей передайте `null` первым аргументом, а путь укажите от корня сайта. Вызов размещают в `local/php_interface/init.php`.

Менеджер получает типы через событие `OnUserTypeBuildList`; для локальной регистрации обработчика используют `addEventHandlerCompatible()`, потому что событие вызывается через классический механизм `GetModuleEvents()`.

## Границы

- Покрывает: класс наследника `BaseType`, константы `USER_TYPE_ID` и `RENDER_COMPONENT`, событие `OnUserTypeBuildList`, режимы `main.*`.
- Не покрывает: создание поля с новым типом и замену отрисовки существующего поля.
- Смежное — `@docs/cms-basics/userfields/api.md`, `@docs/cms-basics/userfields/override-rendering.md`.

## Как выбрать

- Хватает поведения готового типа — наследовать `StringType` или другой готовый тип.
- Нужен свой формат хранения — наследовать `BaseType` и реализовать `getDbColumnType()`.
- Нужна своя разметка — задать `RENDER_COMPONENT` и шаблоны всех режимов.

## Пример

```php
namespace Vendor\Project\UserField\Types;

use Bitrix\Main\Localization\Loc;
use Bitrix\Main\UserField\Types\StringType;
use CUserTypeManager;

Loc::loadMessages(__FILE__);

class CodeType extends StringType
{
    public const USER_TYPE_ID = 'vendor_code';
    public const RENDER_COMPONENT = 'vendor:main.field.code';

    public static function getDescription(): array
    {
        return [
            'DESCRIPTION' => Loc::getMessage('VENDOR_CODE_TYPE_DESCRIPTION'),
            'BASE_TYPE' => CUserTypeManager::BASE_TYPE_STRING,
        ];
    }
}
```

Регистрация типа:

```php
use Bitrix\Main\EventManager;
use Vendor\Project\UserField\Types\CodeType;

EventManager::getInstance()->addEventHandlerCompatible(
    'main',
    'OnUserTypeBuildList',
    [CodeType::class, 'getUserTypeDescription']
);
```

## Параметры

Режимы шаблонов компонента: `main.view`, `main.edit`, `main.edit_form`, `main.admin_settings`, `main.filter_html`, `main.admin_list_view_html`, `main.admin_list_edit_html`, `main.public_text`. Если папки нужного режима нет, компонент ищет `.default`, а без нее выводит ошибку шаблона.

## Антипаттерны

### ❌ Наследование BaseType без getDbColumnType()
**Почему плохо:** метод объявлен абстрактным и задает тип колонки в базе данных. Без него класс не загрузится.
**Как надо:** наследовать готовый тип главного модуля или реализовать `getDbColumnType()` самому.

### ❌ Регистрация обработчика через addEventHandler()
**Почему плохо:** событие вызывается через `GetModuleEvents()`, поэтому обработчик, добавленный обычным способом, не сработает и тип останется неизвестным менеджеру.
**Как надо:** использовать `addEventHandlerCompatible()`.

### ❌ Переопределение RENDER_COMPONENT без шаблонов всех нужных режимов
**Почему плохо:** шаблоны родительского типа не подключаются — константа уже указывает на ваш компонент. Отсутствующий режим даст ошибку шаблона.
**Как надо:** добавлять папки для всех режимов, в которых поле должно появляться, либо не переопределять `RENDER_COMPONENT`.

## Чек-лист

- [ ] Класс типа зарегистрирован в автозагрузке из `local/php_interface/init.php`?
- [ ] Обработчик `OnUserTypeBuildList` добавлен через `addEventHandlerCompatible()`?
- [ ] У класса есть `getDbColumnType()` или он наследует готовый тип?
- [ ] Для всех нужных режимов созданы папки шаблонов, включая `.default`?
- [ ] `RENDER_COMPONENT` переопределен осознанно?

## Связанные разделы

- @docs/cms-basics/userfields/rendering.md — вывод поля методами менеджера.
- @docs/cms-basics/userfields/override-rendering.md — замена стандартной отрисовки.
- @docs/cms-basics/userfields/api.md — создание поля с новым типом.
