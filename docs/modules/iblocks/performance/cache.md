---
title: "Кеширование инфоблоков и теги"
description: "Кеш компонента и его размер, SetResultCacheKeys, тегированный кеш iblock_id_*, сброс по тегу и кеш ORM с параметром cache."
ai_summary: "Компонент кеширует весь $arResult, поэтому лишние поля раздувают кеш-файл. Размер сокращают через SetResultCacheKeys, данные инфоблоков кешируют с тегами iblock_id_* и сбрасывают clearByTag, а в ORM используют параметр cache с ttl."
tags: [bitrix, iblock, cache, tagged-cache, components]
---

# Кеширование инфоблоков и теги

## Описание

По умолчанию компонент кеширует весь массив `$arResult`. Если в нем много
полей или вложенных данных, размер кеш-файла растет, а скорость чтения падает.
Проверить размер можно так: открыть `/bitrix/cache/`, найти папку компонента
(например, `news.list`), открыть самый свежий файл — если он больше 1 МБ,
кеш избыточен.

Размер сокращают в три шага: объявить нужные ключи через
`$this->SetResultCacheKeys(['ID', 'NAME', 'DATE_ACTIVE_FROM'])`, убрать лишние
поля из `$arResult` и проверить размер нового файла. Если данные для
`component_epilog.php` формируются в `result_modifier.php`, их помещают
в `$arResult` и добавляют ключ в `SetResultCacheKeys()`.

Для данных инфоблоков используют тегированный кеш: регистрируют тег
`iblock_id_{ID}` и сбрасывают его при изменении данных. Кеш без тегов
показывает устаревшие цены, остатки и списки.

В ORM кеш включают параметром `cache` с `ttl` и `cache_joins`. Такой кеш
эффективен, если данные обновляются не чаще раза в час; при частых изменениях
кеширование отключают.

## Границы

- Покрывает: кеш `$arResult`, `SetResultCacheKeys()`, теги `iblock_id_*`, `clearByTag()` и кеш ORM с параметром `cache`.
- Не покрывает: общую модель кеширования и оптимизацию запросов.
- Оптимизация выборок — `@docs/modules/iblocks/performance/selection.md`; сброс кеша в ORM — `@docs/modules/iblocks/architecture/compatibility.md`; кеш SEO — `@docs/modules/iblocks/api/seo-inherited-properties.md`.

## Как выбрать

- Данные обновляются не чаще раза в час — кеш ORM с `ttl` и `cache_joins`.
- Данные меняются часто — отключить кеш или сбрасывать по тегу.
- Компонент отдает большой `$arResult` — ограничить ключи через `SetResultCacheKeys()`.

## Параметры

- `SetResultCacheKeys([...])` — ключи `$arResult`, попадающие в кеш.
- `registerTag('iblock_id_123')` — регистрация тега.
- `clearByTag('iblock_id_123')` — сброс кеша по тегу.
- `startTagCache()` / `endTagCache()` — границы тегированного кеша.
- `cache` => `['ttl' => 3600, 'cache_joins' => true]` — кеш ORM.

## Пример

```php
$cache = new \CPHPCache();
if ($cache->InitCache(3600, 'active_elements_count', '/stats/'))
{
    $count = $cache->GetVars()['count'];
}
else
{
    if ($cache->StartDataCache())
    {
        // Регистрируем тег для автоматического сброса при изменении инфоблока
        $taggedCache = \Bitrix\Main\Application::getInstance()->getTaggedCache();
        $taggedCache->startTagCache('/stats/');
        $taggedCache->registerTag('iblock_id_123');
        $taggedCache->endTagCache();

        $cache->EndDataCache(['count' => $count]);
    }
}
```

Сброс при изменении данных:

```php
$taggedCache = \Bitrix\Main\Application::getInstance()->getTaggedCache();
$taggedCache->clearByTag('iblock_id_123');
```

## Антипаттерны

### ❌ Кеш данных инфоблока без тегов
**Почему плохо:** после изменения элемента кеш остается старым, пока не истечет
`ttl`; на сайте показываются устаревшие данные.
**Как надо:** регистрировать тег `iblock_id_{ID}` и сбрасывать его при записи.

### ❌ Кеширование всего `$arResult` без ограничений
**Почему плохо:** кеш-файлы разрастаются, чтение с диска замедляется,
растет нагрузка на диск.
**Как надо:** оставлять только используемые поля и задавать
`SetResultCacheKeys()`.

### ❌ Кеш пользовательских данных без учета `USER_ID`
**Почему плохо:** один пользователь видит данные другого — утечка
персональных данных.
**Как надо:** включать `USER_ID` в ключ кеша или не кешировать такие данные.

## Чек-лист

- [ ] Ограничен ли кеш компонента через `SetResultCacheKeys()`?
- [ ] Зарегистрирован ли тег `iblock_id_{ID}` для данных инфоблока?
- [ ] Вызывается ли `clearByTag()` при изменении данных?
- [ ] Включен ли `USER_ID` в ключ, если кешируются персональные данные?
- [ ] Задан ли `ttl` в параметре `cache`, если данные меняются редко?

## Связанные разделы

- @docs/modules/iblocks/performance/selection.md — оптимизация выборок.
- @docs/modules/iblocks/architecture/compatibility.md — сброс кеша в ORM.
- @docs/modules/iblocks/api/seo-inherited-properties.md — кеш SEO-значений.
