---
title: "Примеры выборок для компонентов"
description: "Подготовка данных для bitrix:news.list и news.detail через ORM: список новостей с разделом и источником, детальная страница с фото и HTML."
ai_summary: "В result_modifier.php компонента данные собирают через query() с setSelect: свойства, SOURCE.VALUE и связь IBLOCK_SECTION загружаются одним запросом. Для детальной страницы дополнительно выбирают PHOTO.VALUE и PHOTO.DESCRIPTION, а HTML-свойство фильтруют перед выводом."
tags: [bitrix, iblock, components, query, examples]
---

# Примеры выборок для компонентов

## Описание

Данные для шаблона компонента готовят в `result_modifier.php`, используя уже
скомпилированные сущности инфоблока. Все примеры предполагают инфоблок
с символьным кодом API `News`, свойства `AUTHOR`, `SOURCE`, `TAGS`, `PHOTO`
и раздел «Мероприятия».

Перед запросом выполняют компиляцию:

```php
\Bitrix\Iblock\IblockTable::compileEntity('News');
$elementNewsClass = \Bitrix\Iblock\Elements\ElementNewsTable::class;
```

Ключевой прием — загружать связанные данные в `setSelect()`: строковое
свойство указывают напрямую (`AUTHOR`), у списка выбирают `SOURCE.VALUE`,
а раздел подгружают псевдонимом `'SECTION_' => 'IBLOCK_SECTION'`. Тогда
шаблон получает все данные без дополнительных запросов.

Для детальной страницы выбирают `PHOTO.VALUE` и `PHOTO.DESCRIPTION`:
`PropertyValue` отдает `ID` файла и описание, а путь строят через
`CFile::GetPath()`.

## Границы

- Покрывает: выборки для `bitrix:news.list` и `news.detail` в `result_modifier.php` — свойства, `SOURCE.VALUE`, связь `IBLOCK_SECTION`, `PHOTO`.
- Не покрывает: кеширование компонента и общую оптимизацию выборок.
- Оптимизация выборок — `@docs/modules/iblocks/performance/selection.md`; кеш компонента — `@docs/modules/iblocks/performance/cache.md`; чтение полей — `@docs/modules/iblocks/api/fields-read.md`.

## Как выбрать

- Нужен список с разделом и источником — `setSelect()` со `SOURCE.VALUE` и псевдонимом раздела.
- Нужна детальная страница с фото — `PHOTO.VALUE` и `PHOTO.DESCRIPTION` плюс `CFile::GetPath()`.

## Параметры

- `setSelect()` — список полей, свойств и связей.
- `SOURCE.VALUE` — значение списочного свойства.
- `'SECTION_' => 'IBLOCK_SECTION'` — псевдоним связи раздела.
- `PHOTO.VALUE`, `PHOTO.DESCRIPTION` — файл и его описание.
- `whereNot()` — исключение записи из выборки.

## Пример

Список активных новостей:

```php
$news = $elementNewsClass::query()
    ->setSelect([
        'ID',
        'NAME',
        'AUTHOR',                       // строка — напрямую
        'SOURCE.VALUE',                 // список — VALUE, а не SOURCE
        'DATE_ACTIVE_FROM',
        'SECTION_' => 'IBLOCK_SECTION', // подгружаем раздел за один запрос
    ])
    ->where('ACTIVE', 'Y')
    ->setOrder(['DATE_ACTIVE_FROM' => 'DESC'])
    ->setLimit(10)
    ->fetchCollection()
;

foreach ($news as $item)
{
    $arResult['NEWS'][] = [
        'ID'      => $item->getId(),
        'NAME'    => $item->getName(),
        'AUTHOR'  => $item->get('AUTHOR') ?: '—',
        'SOURCE'  => $item->get('SOURCE')?->getItem()?->getValue() ?: '—',
        'DATE'    => $item->getDateActiveFrom()?->format('d.m.Y'),
        'SECTION' => $item->getIblockSection()?->getName() ?: 'Без раздела',
    ];
}
```

Детальная страница с фото:

```php
$element = $elementNewsClass::query()
    ->setSelect([
        'ID', 'NAME', 'AUTHOR',
        'PHOTO.VALUE', 'PHOTO.DESCRIPTION',
        'SUMMARY', // HTML-свойство
        'SECTION_' => 'IBLOCK_SECTION',
    ])
    ->where('CODE', $arParams['ELEMENT_CODE'] ?? '')
    ->setLimit(1)
    ->fetchObject()
;
```

## Антипаттерны

### ❌ Выборка всех свойств `*` в компоненте
**Почему плохо:** лишние поля увеличивают размер кеша и время запроса,
а часть данных в шаблоне не используется.
**Как надо:** перечислять только поля из `$arResult`.

### ❌ Вывод HTML-свойства без фильтрации
**Почему плохо:** значение свойства может содержать пользовательский HTML,
прямой вывод создает риск XSS.
**Как надо:** фильтровать ненадежные данные через `HtmlFilter` перед выводом.

### ❌ Загрузка раздела отдельным запросом в цикле
**Почему плохо:** для каждой новости выполняется дополнительный запрос.
**Как надо:** добавлять `'SECTION_' => 'IBLOCK_SECTION'` в `setSelect()`.

## Чек-лист

- [ ] Перечислены ли в `setSelect()` только поля, которые использует шаблон?
- [ ] Загружается ли раздел через псевдоним `'SECTION_' => 'IBLOCK_SECTION'` в одном запросе?
- [ ] Выбираются ли у списочного свойства `SOURCE.VALUE`, а не `SOURCE`?
- [ ] Фильтруется ли HTML-свойство через `HtmlFilter` перед выводом?

## Связанные разделы

- @docs/modules/iblocks/api/fields-read.md — чтение элементов.
- @docs/modules/iblocks/performance/selection.md — оптимизация выборок.
- @docs/modules/iblocks/performance/cache.md — кеш компонента.
