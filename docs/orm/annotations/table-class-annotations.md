---
title: "ORM D7: аннотации для классов таблиц"
description: "Как orm:annotate описывает статические методы Table-класса в отдельном файле-заглушке, не изменяя исходный класс таблицы."
ai_summary: "Команда orm:annotate записывает в файл аннотаций заглушку класса таблицы с phpDoc-блоком. Исходный файл класса таблицы не изменяется. Заглушка описывает типы результатов статических методов: query, getByPrimary, getById, getList, getEntity, createObject, createCollection, wakeUpObject, wakeUpCollection."
tags: [bitrix, d7, orm, annotations, datamanager, phpdocs]
---

# ORM D7: аннотации для классов таблиц

## Описание

Команда `orm:annotate` записывает в файл аннотаций заглушку класса таблицы с
phpDoc-блоком. Исходный файл класса таблицы команда не изменяет: вся информация
для IDE остается в сгенерированном файле, а рабочий код `Table`-класса не
засоряется служебными комментариями.

Заглушка описывает типы результатов статических методов. Благодаря этому IDE
подсказывает методы для работы с сущностью: построение запросов, получение
данных, создание объектов и коллекций. Без заглушки статические вызовы
воспринимаются как методы `DataManager` с общими типами.

В заглушке класс таблицы наследует `\Bitrix\Main\ORM\Data\DataManager`, но не
содержит реализации. Это описание типов, а не копия класса.

## Границы

- Покрывает: заглушку класса таблицы с phpDoc и типы статических методов `query`, `getByPrimary`, `getList`, `createObject`, `wakeUpObject`.
- Не покрывает: классы `EO_*` для объектов и коллекций, пути файла аннотаций.
- Смежное — `@docs/orm/annotations/generated-entity-classes.md`, `@docs/orm/annotations/output-file-and-inside.md`.

## Параметры

Заглушка `UserTable` описывает следующие статические методы:

- `query()` — возвращает `EO_User_Query`;
- `getByPrimary($primary, array $parameters = [])` — возвращает `EO_User_Result`;
- `getById($id)` — возвращает `EO_User_Result`;
- `getList(array $parameters = [])` — возвращает `EO_User_Result`;
- `getEntity()` — возвращает `EO_User_Entity`;
- `createObject($setDefaultValues = true)` — возвращает `EO_User`;
- `createCollection()` — возвращает `EO_User_Collection`;
- `wakeUpObject($row)` — возвращает `EO_User`;
- `wakeUpCollection($rows)` — возвращает `EO_User_Collection`.

## Пример

```php
/**
 * @method static EO_User_Query query()
 * @method static EO_User_Result getByPrimary($primary, array $parameters = [])
 * @method static EO_User_Result getById($id)
 * @method static EO_User_Result getList(array $parameters = [])
 * @method static EO_User_Entity getEntity()
 * @method static \Bitrix\Main\EO_User createObject($setDefaultValues = true)
 * @method static \Bitrix\Main\EO_User_Collection createCollection()
 * @method static \Bitrix\Main\EO_User wakeUpObject($row)
 * @method static \Bitrix\Main\EO_User_Collection wakeUpCollection($rows)
 */
class UserTable extends \Bitrix\Main\ORM\Data\DataManager
{
}
```

Это пример заглушки `UserTable`, которая описывает типы результатов статических
методов. Реальный класс таблицы остается без изменений.

## Антипаттерны

### ❌ Ожидать, что `orm:annotate` изменит файл класса таблицы
**Почему плохо:** команда не редактирует исходный класс, поэтому искать
добавленный phpDoc в `UserTable.php` бесполезно.
**Как надо:** смотреть заглушку в файле аннотаций, путь к которому задается
аргументом `output` или опцией `--inside`.

### ❌ Вручную дублировать `@method` в классе таблицы
**Почему плохо:** ручные аннотации расходятся с картой полей и не обновляются
при ее изменении, а исходный класс обрастает служебным кодом.
**Как надо:** менять карту полей и запускать `orm:annotate`, чтобы заглушка
пересоздалась.

### ❌ Считать заглушку реализацией класса
**Почему плохо:** в заглушке нет логики, только объявления типов; попытка
дописать туда методы не повлияет на работу ORM.
**Как надо:** реализацию размещать в настоящем классе `Table`, а заглушку
оставлять сгенерированной.

## Чек-лист

- [ ] Заглушка ищется в файле аннотаций, а не в `UserTable.php`?
- [ ] `@method` не дублируются вручную в классе таблицы?
- [ ] Реализация методов находится в настоящем классе `Table`?
- [ ] Типы возврата заглушки соответствуют сгенерированным `EO_*`-классам?

## Связанные разделы

- @docs/orm/annotations/generated-entity-classes.md — классы `EO_*`.
- @docs/orm/annotations/orm-annotate-command.md — запуск генерации.
- @docs/orm/annotations/output-file-and-inside.md — выбор файла аннотаций.
