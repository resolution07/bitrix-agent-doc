---
title: "Применение правил ранжирования к индексу"
description: "Пересчет весов через StartUpdate() и NextUpdate(): порядок правил, счетчики DONE и TODO, ограничение попыток и внешние движки."
ai_summary: "StartUpdate() сбрасывает CUSTOM_RANK документов и отметки правил, NextUpdate() применяет одно правило и возвращает DONE и TODO. Пересчет обновляет только основное хранилище, для Sphinx и OpenSearch нужна полная переиндексация. Два пересчета одновременно запускать нельзя."
tags: [bitrix, search, quality, ranking, update]
---

# Применение правил ранжирования к индексу

## Описание

Пересчет через `StartUpdate()` и `NextUpdate()` обновляет веса только в основном хранилище. Он подходит для Bitrix, MySQL и PostgreSQL. Эти методы не отправляют новые веса в Sphinx и OpenSearch: для применения измененных правил к их документам выполните полную переиндексацию. Значение `TODO = 0` само по себе не подтверждает обновление внешнего индекса.

`StartUpdate()` начинает пересчет: помечает все правила как непримененные и сбрасывает `CUSTOM_RANK` существующих документов в `0`. `NextUpdate()` применяет одно правило и возвращает счетчики `DONE` и `TODO`. Значение `false` сообщает, что класс не смог обновить документ или отметку правила; текст ошибки находится в `LAST_ERROR`.

Правила применяются по возрастанию `SITE_ID`, `MODULE_ID`, `PARAM1`, `PARAM2` и `ITEM_ID`. Позднее примененное правило заменяет вес, заданный ранее.

## Границы

- Покрывает: `CSearchCustomRank::StartUpdate()` и `NextUpdate()` — порядок применения правил, счётчики `DONE` и `TODO`, ограничение попыток.
- Не покрывает: создание и изменение правил ранжирования и порядок выдачи.
- Создание правил — `@docs/modules/search/quality/custom-ranking.md`; полная переиндексация — `@docs/modules/search/maintenance/reindexing-scope.md`.

## Как выбрать

- Если движок Bitrix, MySQL или PostgreSQL — пересчёт через `StartUpdate()` и `NextUpdate()`.
- Если движок Sphinx или OpenSearch — после пересчёта выполнить полную переиндексацию.

## Параметры

- `StartUpdate()` — запускает полный пересчет и сбрасывает прежние веса.
- `NextUpdate()` — применяет одно правило. Возвращает массив с `DONE` и `TODO` либо `false`.
- `$maxAttempts` — максимальное число последовательных ошибок в примере ниже. Передавайте целое число не меньше `1`.
- `TODO = 0` — все правила применены к основному хранилищу.

Наличие конкретного `ITEM_ID` не дает приоритета над правилом с заполненным `PARAM1`. Для правила отдельного элемента укажите также соответствующие ему `PARAM1` и `PARAM2`. Не создавайте правила с одинаковым набором условий: устойчивый порядок для дублей не задан.

## Пример

Функция запускает пересчет и продолжает его до `TODO = 0`, допуская не более трех последовательных ошибок:

```php
use Bitrix\Main\DB\SqlQueryException;
use Bitrix\Main\Loader;

if (!Loader::includeModule('search'))
{
    throw new \RuntimeException('Модуль search не установлен');
}

function applyCustomRankRules(int $maxAttempts = 3): array
{
    if ($maxAttempts < 1)
    {
        throw new \InvalidArgumentException('Число попыток должно быть положительным');
    }

    $customRank = new \CSearchCustomRank();
    $customRank->StartUpdate();
    $failedAttempts = 0;

    while (true)
    {
        try
        {
            $progress = $customRank->NextUpdate();
        }
        catch (SqlQueryException $exception)
        {
            $failedAttempts++;
            if ($failedAttempts >= $maxAttempts)
            {
                throw new \RuntimeException(
                    'Не удалось применить правила ранжирования',
                    0,
                    $exception
                );
            }

            continue;
        }

        if ($progress === false)
        {
            $failedAttempts++;
            if ($failedAttempts >= $maxAttempts)
            {
                throw new \RuntimeException($customRank->LAST_ERROR);
            }

            continue;
        }

        $failedAttempts = 0;
        if ((int)$progress['TODO'] === 0)
        {
            return $progress;
        }
    }
}

$progress = applyCustomRankRules();
```

## Антипаттерны

### ❌ Два пересчета одновременно
**Почему плохо:** оба процесса меняют общие отметки `APPLIED`, и число оставшихся правил становится недостоверным.
**Как надо:** запускать пересчет в одном фоновом задании в период низкой нагрузки.

### ❌ Расчет на `TODO = 0` при внешнем движке
**Почему плохо:** пересчет не отправляет новые веса в Sphinx и OpenSearch.
**Как надо:** после пересчета выполнить полную переиндексацию для внешнего движка.

### ❌ Игнорирование промежуточного состояния после ошибки
**Почему плохо:** обработанные правила сохраняют `APPLIED = Y`, остальные остаются `N`, и повторный запуск с нуля не нужен.
**Как надо:** продолжать тот же процесс через `NextUpdate()`; полный проход запускать только при неизвестном состоянии.

## Чек-лист

- [ ] `StartUpdate()` вызван один раз перед циклом `NextUpdate()`?
- [ ] Цикл завершается по `TODO = 0`, а не по числу итераций?
- [ ] Серия ошибок ограничена максимальным числом попыток?
- [ ] Для внешнего движка запланирована полная переиндексация?
- [ ] Пересчёт не запускается параллельно вторым процессом?

## Связанные разделы

- @docs/modules/search/quality/custom-ranking.md — создание правил.
- @docs/modules/search/maintenance/reindexing-scope.md — полная переиндексация.
- @docs/modules/search/engines/api-differences.md — поведение движков.
