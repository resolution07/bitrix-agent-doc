---
title: "Ссылки навигации, AdminPageNavigation и контроллеры"
description: "Методы addParams и clearParams для сборки URL страниц, класс AdminPageNavigation для административного раздела и готовый объект навигации в контроллере."
ai_summary: "addParams() добавляет параметры навигации в адрес, clearParams() удаляет их; оба изменяют переданный объект Uri, поэтому для нескольких ссылок нужен clone. AdminPageNavigation наследует PageNavigation, сам вызывает initFromUri и разрешает размеры 10–500. В контроллере аргумент типа PageNavigation подставляется ядром с идентификатором nav и размером от 1 до 50."
tags: [bitrix, pagination, addparams, adminpagenavigation, controller]
---

# Ссылки навигации, AdminPageNavigation и контроллеры

## Описание

Компонент `bitrix:main.pagenavigation` выводит готовые ссылки. Собирать адрес вручную нужно, когда навигация встраивается в собственный шаблон или ссылка строится вне компонента.

- `addParams($uri, $sef, $page, $size)` — добавляет параметры навигации. Третий аргумент задает номер страницы, четвертый — размер; без четвертого аргумента в ссылку попадет только номер.
- `clearParams($uri, $sef)` — удаляет параметры текущей навигации и возвращает базовый адрес списка, например для ссылки на первую страницу.

Аргумент `$sef` выбирает формат: в режиме ЧПУ параметры добавляются в путь, иначе — в строку запроса. Оба формата совместимы с `initFromUri()`.

Класс `\Bitrix\Main\UI\AdminPageNavigation` наследует `PageNavigation` и подставляет настройки административного раздела: размеры `10`, `20`, `50`, `100`, `200`, `500`, разрешенный показ всех записей и автоматический вызов `initFromUri()` в конструкторе.

## Пример

```php
use Bitrix\Main\UI\PageNavigation;
use Bitrix\Main\Web\Uri;

/**
 * Ссылка на текущую страницу с параметрами навигации
 * Оба формата поддерживает метод PageNavigation::initFromUri()
 */
$uri = new Uri('https://example.com/items/');
$pagination = new PageNavigation('my-items');

// ЧПУ-формат
$isHumanUrl = true;
echo (string)$pagination->addParams(clone $uri, $isHumanUrl, 3);
// https://example.com/items/my-items/page-3/

// GET-формат
$isHumanUrl = false;
echo (string)$pagination->addParams(clone $uri, $isHumanUrl, 3);
// https://example.com/items/?my-items=page-3
```

В контроллере объект создавать не нужно: объявите аргумент типа `PageNavigation`, и ядро подставит готовый объект с идентификатором `nav` и прочитанными параметрами адреса.

```php
final class Iblock extends Controller
{
    // ...

    public function paginationAction(\Bitrix\Main\UI\PageNavigation $pagination): array
    {
        return [
            'page' => $pagination->getCurrentPage(),
            'size' => $pagination->getPageSize(),
            'limit' => $pagination->getLimit(),
            'offset' => $pagination->getOffset(),
        ];
    }
}
```

## Антипаттерны

### ❌ Передача одного объекта Uri в несколько вызовов addParams()
**Почему плохо:** методы изменяют переданный объект адреса, а не его копию, поэтому параметры каждой следующей страницы добавляются поверх предыдущих и ссылки ломаются.
**Как надо:** передавать копию через `clone` для каждой ссылки.

### ❌ Повторный вызов initFromUri() у AdminPageNavigation
**Почему плохо:** конструктор уже прочитал параметры; повторный вызов и настройки после конструктора на разбор адреса не влияют, а поведение становится непредсказуемым.
**Как надо:** сразу после создания задавать только `setRecordCount()` и проверять номер страницы самостоятельно.

### ❌ Ожидание в контроллере размера страницы больше 50 или двух независимых списков
**Почему плохо:** ядро жестко задает идентификатор `nav` и диапазон размеров от 1 до 50. Размер вне диапазона не применится, а два списка получат один номер страницы.
**Как надо:** для таких случаев создавать объект `PageNavigation` вручную.

## Связанные разделы

- @docs/cms-basics/page-navigation/class-pagenavigation.md — контракты методов.
- @docs/cms-basics/page-navigation/display-and-large-tables.md — вывод навигации.
- @docs/framework/controllers/request-parameters.md — параметры запроса в контроллерах.
