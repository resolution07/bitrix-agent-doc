---
title: "Служебные команды: ORM, очереди, локализация, обновления"
description: "Встроенные команды orm:annotate, messenger:consume, translate:index, update:modules, update:versions и update:languages с примерами запуска."
ai_summary: "orm:annotate генерирует аннотации ORM-полей. messenger:consume обрабатывает очереди. translate:index индексирует языковые файлы. update:modules, update:versions и update:languages обновляют модули и языковые пакеты и требуют подтверждения."
tags: [bitrix, console, orm, messenger, localization, updates]
---

# Служебные команды: ORM, очереди, локализация, обновления

## Описание

Кроме генераторов, Bitrix Framework включает команды для эксплуатации.

**ORM.** Команда `orm:annotate` сканирует ORM-сущности и генерирует аннотации для их полей. Без аргументов она обрабатывает все модули, опция `-m` ограничивает список модулей, `--clean` перегенерирует все аннотации.

**Обмен сообщениями.** Команда `messenger:consume` запускает обработку очереди сообщений. Без аргументов запускает обработчик для всех очередей. Имена конкретных очередей разделяются пробелами. Опция `--sleep` задает паузу между проходами, `--time-limit` ограничивает время работы.

**Локализация.** Команда `translate:index` индексирует языковые файлы для локализации. По умолчанию сканирует папку `/bitrix/modules/`, опция `--path` задает конкретный путь.

**Обновления.** Команды `update` показывают список изменений и запрашивают подтверждение перед выполнением. `update:modules` обновляет модули, `update:versions` обновляет модули до указанных версий по JSON-файлу, `update:languages` обновляет языковые файлы.

Эти команды рассчитаны на запуск в терминале или через cron с `--no-interaction`. Для команд обновления отсутствие подтверждения в автоматическом режиме может остановить выполнение, поэтому проверяйте доступные опции через `help`.

## Границы

- Покрывает: `orm:annotate`, `messenger:consume`, `translate:index`, `update:modules`, `update:versions`, `update:languages` и их опции.
- Не покрывает: генераторы `make` и общий запуск консоли.
- Смежное — `@docs/orm/annotations/orm-annotate-command.md` — `orm:annotate`; `@docs/framework/messenger/worker-modes.md` — обработка очередей.

## Как выбрать

- Если аннотации нужны для всех модулей — `orm:annotate` без аргументов, для части — `-m`.
- Если аннотации нужно перегенерировать полностью — `--clean`.
- Если обновление идет до конкретных версий — `update:versions` с JSON-файлом.
- Если нужен ограниченный тестовый запуск очереди — `--time-limit`.

## Параметры

- `orm:annotate [-m main,iblock,crm] [--clean]` — генерация аннотаций ORM.
- `messenger:consume [очереди] [--sleep N] [--time-limit N]` — обработка очередей.
- `translate:index [--path=/local/modules/my.module]` — индексация языковых файлов.
- `update:modules [-m main,iblock,ui]` — обновление модулей.
- `update:versions <json>` — обновление до версий из JSON-файла.
- `update:languages [-l it,br,tr]` — обновление языковых пакетов.

## Пример

```bash prompt="$"
# Сгенерировать аннотации для всех модулей
$ php bitrix.php orm:annotate

# Сгенерировать аннотации для конкретных модулей
$ php bitrix.php orm:annotate -m main,iblock,crm

# Перегенерировать все аннотации
$ php bitrix.php orm:annotate --clean
```

```bash prompt="$"
# Установить паузу между проходами в 11 секунд
$ php bitrix.php messenger:consume --sleep 11

# Ограничить время работы 10 минутами
$ php bitrix.php messenger:consume --time-limit 600
```

## Антипаттерны

### ❌ Запуск `update:modules` без резервной копии
**Почему плохо:** обновление изменяет файлы ядра и модулей, при сбое откат без копии невозможен.
**Как надо:** создавать резервную копию перед обновлением и проверять список изменений, который показывает команда.

### ❌ Бесконтрольный `messenger:consume` без лимита времени на отладке
**Почему плохо:** команда работает в бесконечном цикле, и тестовый запуск занимает процесс.
**Как надо:** на время проверки использовать `--time-limit`.

## Чек-лист

- [ ] Перед `update:modules` создана резервная копия?
- [ ] Аннотации ограничены нужными модулями через `-m`, а не гоняются по всем?
- [ ] Для тестового `messenger:consume` задан `--time-limit`?
- [ ] Для автоматического запуска добавлена опция `--no-interaction`?
- [ ] Список опций проверен через `help`, если команда обновления ждет подтверждения?

## Связанные разделы

- @docs/framework/messenger/worker-modes.md — режимы обработки очередей.
- @docs/orm/annotations/orm-annotate-command.md — команда `orm:annotate`.
- @docs/framework/console-commands/running-commands.md — запуск и справка.
