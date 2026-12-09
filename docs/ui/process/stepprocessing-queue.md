---
title: "Очередь шагов и серверная часть ui.stepprocessing"
description: "Параметр queue в ui.stepprocessing, ключи ответа STATUS, PROCESSED_ITEMS, TOTAL_ITEMS, SUMMARY, DOWNLOAD_LINK, действия cancel и finalize, пример контроллера."
ai_summary: "Шаг очереди описывают поля action, title, progressBarTitle, controller, params, finalize, handlers. Действие контроллера возвращает STATUS PROGRESS или COMPLETED, PROCESSED_ITEMS, TOTAL_ITEMS, SUMMARY, WARNING, FINALIZE, NEXT_ACTION, DOWNLOAD_LINK. Кнопка остановки вызывает действие cancel, завершение — finalize; оба получают только параметры процесса."
tags: [bitrix, ui, stepprocessing, php, queue, ajax]
---

# Очередь шагов и серверная часть ui.stepprocessing

## Описание

Параметр `queue` — массив шагов. Каждый элемент описывает одно действие контроллера. Шаги идут в порядке массива; расширение переходит к следующему, когда контроллер вернул `STATUS` со значением `COMPLETED`. Очередь обязательна: без нее хотя бы с одним шагом расширение прерывает первый же запрос ошибкой.

## Границы

- Покрывает: параметр `queue`, поля шага, ключи ответа `STATUS`, `PROCESSED_ITEMS`, `TOTAL_ITEMS`, `SUMMARY`, `DOWNLOAD_LINK` и действия `cancel` и `finalize`.
- Не покрывает: параметры процесса и состояния с обработчиками.
- Смежное — `@docs/ui/process/stepprocessing.md`; `@docs/ui/process/stepprocessing-options.md`.

## Как выбрать

- Остались необработанные записи — верните `STATUS: 'PROGRESS'`, и запрос шага повторится.
- Шаг обработан полностью — верните `STATUS: 'COMPLETED'`, и расширение перейдет к следующему.

## Параметры

| Поле шага | Тип | Описание |
| --- | --- | --- |
| `action` | `string` | Имя действия контроллера или компонента. Без него процесс прерывается ошибкой |
| `title` | `string` | Текст, который диалог показывает при переходе на шаг |
| `progressBarTitle` | `string` | Подпись перед счетчиком. На экран не попадает |
| `controller` | `string` | Контроллер шага вместо основного; работает только при `controller` у процесса |
| `params` | `Object` | Дополнительные поля запроса шага |
| `finalize` | `boolean` | Помечает шаг завершающим; учитывается наличие поля, а не значение |
| `handlers` | `Object` | Обработчики, которые работают только на этом шаге |

Действие шага — обычное действие контроллера `\Bitrix\Main\Engine\Controller`. Ответ читается по ключам:

| Ключ | Описание |
| --- | --- |
| `STATUS` | `PROGRESS` — повторить запрос, `COMPLETED` — перейти к следующему шагу; другое значение считается ошибкой |
| `PROCESSED_ITEMS` | Число обработанных записей для индикатора |
| `TOTAL_ITEMS` | Общее число записей; при нуле индикатор скрыт |
| `SUMMARY` и `SUMMARY_HTML` | Текст вместо текста шага; вставляется как HTML без экранирования |
| `WARNING` | Предупреждение желтой плашкой, не прерывает операцию |
| `FINALIZE` | Признак завершающего запроса: после него вызывается действие `finalize` |
| `NEXT_ACTION`, `NEXT_CONTROLLER` | Куда отправить следующий запрос при `STATUS = PROGRESS` |
| `DOWNLOAD_LINK`, `FILE_NAME` | Ссылка на готовый файл и имя для атрибута `download` |
| `DOWNLOAD_LINK_NAME`, `CLEAR_LINK_NAME` | Подписи кнопок скачивания и удаления файла |

Кнопка остановки прерывает текущий запрос и отправляет действие `cancel` с параметрами процесса и полем `cancelingAction`. Ответ `STATUS = COMPLETED` завершает процесс. Завершающий запрос уходит к действию `finalize`, если контроллер вернул `FINALIZE` или последний шаг помечен `finalize`. В запросы отмены и завершения попадают только параметры процесса и токен — значения полей формы не приходят.

## Пример

```js
ProcessManager.create({
    id: 'documentExport',
    controller: 'my:content.DocumentExport',
    queue: [
        {
            action: 'countDocuments',
            title: 'Считаю документы',
        },
        {
            action: 'export',
            title: 'Собираю документы',
            progressBarTitle: 'Обработано документов:',
        },
    ],
});
```

```php
<?php

namespace My\Content\Infrastructure\Controller\Ajax;

use Bitrix\Main\Application;
use Bitrix\Main\Engine\Controller;
use Bitrix\Main\Error;
use My\Content\DocumentTable;

final class DocumentExport extends Controller
{
    private const STORAGE_CATEGORY = 'my.content.document.export';
    private const PORTION = 100;

    public function exportAction(): ?array
    {
        $token = (string)$this->getRequest()->get('PROCESS_TOKEN');
        if ($token === '')
        {
            $this->addError(new Error('Не передан токен процесса', 'PROCESS_TOKEN_MISSING'));

            return null;
        }

        $storage = Application::getInstance()->getLocalSession(self::STORAGE_CATEGORY);
        $state = $storage->get('state');

        if (!is_array($state) || ($state['token'] ?? '') !== $token)
        {
            $state = [
                'token' => $token,
                'lastId' => 0,
                'processed' => 0,
                'total' => DocumentTable::getCount(),
            ];
        }

        $documents =
            DocumentTable::query()
                ->setSelect(['ID', 'TITLE'])
                ->where('ID', '>', $state['lastId'])
                ->setOrder(['ID' => 'ASC'])
                ->setLimit(self::PORTION)
                ->fetchAll()
        ;

        foreach ($documents as $document)
        {
            $state['lastId'] = (int)$document['ID'];
            $state['processed']++;
        }

        $storage->set('state', $state);

        return [
            'STATUS' => count($documents) < self::PORTION ? 'COMPLETED' : 'PROGRESS',
            'PROCESSED_ITEMS' => $state['processed'],
            'TOTAL_ITEMS' => $state['total'],
        ];
    }
}
```

```php
public function cancelAction(): array
{
    Application::getInstance()
        ->getLocalSession(self::STORAGE_CATEGORY)
        ->offsetUnset('state')
    ;

    return ['STATUS' => 'COMPLETED'];
}
```

## Антипаттерны

### ❌ progressBarTitle в расчете на подпись в индикаторе
```js
// ПЛОХО: пользователь подписи не увидит
queue: [{ action: 'export', progressBarTitle: 'Обработано документов:' }]
```
**Почему плохо:** расширение задает подпись индикатору после его сборки, и в разметку она не попадает — под полосой остается только счетчик `60 / 100`.
**Как надо:** возвращать поясняющую строку ключом `SUMMARY` в ответе действия.

### ❌ Пользовательские данные в SUMMARY без экранирования
```php
// ПЛОХО: XSS
return ['STATUS' => 'PROGRESS', 'SUMMARY' => $userComment];
```
**Почему плохо:** текст из `SUMMARY` и `SUMMARY_HTML` диалог вставляет как HTML и не экранирует.
**Как надо:** экранировать данные на стороне контроллера.

### ❌ Поле finalize: false в расчете на обычный шаг
```js
// ПЛОХО: шаг все равно считается завершающим
queue: [{ action: 'export', finalize: false }]
```
**Почему плохо:** расширение проверяет наличие поля, а не значение.
**Как надо:** убирать поле целиком, если шаг не завершающий.

### ❌ Свое действие отмены вместо cancel
```js
// ПЛОХО: расширение всегда обращается к действию cancel
queue: [{ action: 'export', controller: 'my:content.Other' }]
```
**Почему плохо:** имя действия и контроллер отмены не настраиваются: запрос уходит к `cancel` контроллера процесса, а не шага.
**Как надо:** реализовывать `cancelAction()` в контроллере процесса.

## Чек-лист

- [ ] `queue` содержит хотя бы один шаг с `action`?
- [ ] Действие возвращает `STATUS` со значением `PROGRESS` или `COMPLETED`?
- [ ] `SUMMARY` экранирован перед возвратом?
- [ ] Поле `finalize` отсутствует у незавершающих шагов?
- [ ] `cancelAction()` реализован в контроллере процесса?

## Связанные разделы

- @docs/ui/process/stepprocessing.md — обзор и запуск.
- @docs/ui/process/stepprocessing-options.md — параметры процесса.
- @docs/ui/process/stepprocessing-state.md — состояния и обработчики.
