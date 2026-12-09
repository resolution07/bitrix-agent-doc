# Антипаттерны Bitrix Framework

Универсальный набор правил для AI-агентов и разработчиков. Источники: `seeds/antipatterns.md` и антипаттерны, чаще всего встречавшиеся в `output/skills/`. Всего 20 антипаттернов; краткие правила шаблонов — в конце файла. Не добавляйте новые антипаттерны без удаления существующих, иначе внимание модели размывается.

Формат: **❌ Плохо** → **✅ Как надо** — краткое обоснование.

---

## Устаревший API

### 1. Классические классы инфоблоков
**❌** `CIBlockElement`, `CIBlockSection`, `CIBlock` для чтения и записи элементов и разделов.
**✅** `\Bitrix\Iblock\ElementTable`, `\Bitrix\Iblock\SectionTable`, `\Bitrix\Iblock\IblockTable`.
Почему: старый API не типизирован, не учитывает `getMap()` и события ORM. Исключение — создание типа/инфоблока, свойств и прав: там классическое API пока остается.

### 2. Заказы и корзина через `CSale*`
**❌** `CSaleOrder`, `CSaleBasket`, `CSaleOrderPropsValue`.
**✅** `\Bitrix\Sale\Order`, `\Bitrix\Sale\Basket`, коллекции оплат и отгрузок.
Почему: только объектная модель заказа гарантирует корректный пересчет, резервирование и события.

### 3. Пользователи через `CUser`
**❌** `CUser::GetList()`, `CUser::GetByID()` в новом коде.
**✅** `\Bitrix\Main\UserTable::getList()` / `getById()`.
Почему: `CUser` — legacy-обертка без типизированных полей и ORM-событий.

### 4. Товары через `CCatalogProduct`
**❌** `CCatalogProduct`, `CPrice`, `CCatalogStore` для чтения и записи.
**✅** `\Bitrix\Catalog\ProductTable`, `PriceTable`, `StoreTable`.
Почему: старый API не поддерживает торговые предложения, склады и документы в полном объеме.

---

## Работа с БД

### 5. Прямой SQL к таблицам `b_*`
**❌** `SELECT ... FROM b_iblock_element`, `UPDATE b_sale_order ...`.
**✅** ORM D7 (`*Table::getList()`, `*Table::update()`) или `SqlExpression` при реальной необходимости.
Почему: прямой SQL обходит события, типы, кеш и переносимость между MySQL и PostgreSQL.

### 6. Legacy-доступ к соединению
**❌** `global $DB`, `$DB->Query()`, `mysql_*`, `mysqli_*`.
**✅** `\Bitrix\Main\Application::getConnection()`, `getSqlHelper()`, `SqlExpression`.
Почему: `mysql_*` удалены в PHP 7+, а `global $DB` ломает D7-соединение и трекер SQL.

### 7. Выборки без `limit` и N+1
**❌** `getList()` без `limit`, `fetchAll()` на большой таблице, запрос в цикле по каждой записи.
**✅** Явный `select`, `limit` + `offset`, пакетная выборка по `@ID`, `QueryHelper::decompose()` для связей.
Почему: это OOM, таймауты и сотни лишних запросов на страницу.

### 8. Неиндексируемый поиск и сортировка
**❌** `LIKE '%текст%'`, фильтр и сортировка по полям без индекса, индекс «на каждый запрос».
**✅** Поиск по префиксу/полному значению, индексы под реальные фильтры, полнотекстовый поиск модуля `search`.
Почему: ведущий `%` отключает индекс, а создание индексов на лету замедляет запись.

---

## Кеширование

### 9. Устаревший менеджер кеша
**❌** `$GLOBALS['CACHE_MANAGER']`, `CPHPCache`, ручная чистка `/bitrix/managed_cache/`.
**✅** `\Bitrix\Main\Data\Cache`, управляемый кеш компонентов, `clearCache()`.
Почему: старый API несовместим с D7 и не участвует в управляемом сбросе.

### 10. Кеш инфоблоков без тегов
**❌** Кеш элементов/разделов без тегов зависимости.
**✅** Теги `iblock_id_<ID>`, `iblock_section_<ID>`, `TI_*` и `cache_joins`.
Почему: без тегов изменения в инфоблоке не сбрасывают кеш, и сайт показывает устаревшие данные.

### 11. Персональный кеш без `USER_ID`
**❌** Кеширование данных пользователя в общий ключ без идентификации.
**✅** Включать `USER_ID` (и группы) в ключ кеша либо не кешировать персональные данные.
Почему: иначе один пользователь увидит данные другого — это утечка.

---

## Архитектура

### 12. Бизнес-логика в шаблонах компонентов
**❌** Запросы, расчеты и запись данных в `template.php` / `component.php`.
**✅** Сервисы и обработчики в `/local/php_interface/`, `/local/lib/`, контроллеры; шаблон только выводит.
Почему: шаблон нельзя переиспользовать и протестировать, а логика дублируется между сайтами.

### 13. `require`/`include` вместо автозагрузки
**❌** Ручное подключение классов через `require_once` по путям.
**✅** Namespace + `Bitrix\Main\Loader::includeModule()` и PSR-4-автозагрузка (`Autoload`).
Почему: ручные подключения конфликтуют, ломаются при переносе и не кешируются.

### 14. `die()`/`exit()` в библиотечном коде
**❌** Завершение скрипта внутри функции, класса или обработчика.
**✅** Исключения (`RuntimeException`, `ArgumentException`) и обработка на верхнем уровне.
Почему: `exit()` убивает AJAX-ответ, обрывает транзакции и не дает обработать ошибку.

### 15. Правки ядра вместо `/local/`
**❌** Изменение файлов в `/bitrix/modules/`, `/bitrix/components/bitrix/`, `/bitrix/php_interface/`.
**✅** Свои модули и компоненты в `/local/`, события и `init.php`, кастомизация через API.
Почему: правки ядра теряются при обновлении и делают проект неподдерживаемым.

---

## Безопасность

### 16. Ввод пользователя в SQL
**❌** Конкатенация `$_GET`/`$_POST`/`$_REQUEST` в текст запроса.
**✅** `where` в ORM, плейсхолдеры `SqlExpression` (`?s`, `?i`, `?f`), `SqlHelper::forSql()`.
Почему: это прямая SQL-инъекция; `$binds` от нее не защищает.

### 17. Некорректное HTML-экранирование
**❌** `htmlspecialchars($value)` без флагов; вывод пользовательских данных как есть.
**✅** `htmlspecialchars($value, ENT_QUOTES, 'UTF-8')` или `HtmlFilter::encode()`.
Почему: без `ENT_QUOTES` не экранируются одинарные кавычки, а без UTF-8 возможны битые символы и обход.

### 18. Пароли и секреты в открытом виде
**❌** Хранение пароля в БД/логах/конфиге открытым текстом, логирование токенов.
**✅** `\Bitrix\Main\UserTable` с хешированием, `Crypto\Cipher`, секреты вне репозитория.
Почему: утечка БД или лога сразу раскрывает учетные записи.

### 19. Неэкранированный HTML в UI-компонентах
**❌** Передача пользовательской строки в `content`/`html` попапа, диалога, колонок грида.
**✅** Экранировать через `BX.Text.encode`/`Text` или передавать DOM-узел.
Почему: это DOM-XSS в административном интерфейсе и на публичных страницах.

### 20. Действия без проверки прав и CSRF
**❌** Изменение данных по запросу без `check_bitrix_sessid()`, проверки групп и прав на объект; пустой `PERMISSIONS` в поиске.
**✅** `check_bitrix_sessid()`, `$USER->CanDoOperation()`, проверка прав на инфоблок/заказ/CRM-сущность.
Почему: иначе действие можно выполнить чужой сессией или получить доступ к чужим данным.

---

## Правила проектирования компонентов

Полные правила и примеры — `docs/framework/components/component-conventions.md`.

1. В начале каждого исполняемого PHP-файла компонента — проверка `B_PROLOG_INCLUDED` и `die()`. Это `class.php`, `component.php`, `.description.php`, `.parameters.php`, `template.php`, `result_modifier.php`, `component_epilog.php`, `section.php`. Исключение — языковые файлы `lang/**/*.php`.
2. `Loc::loadMessages(__FILE__)` вызывают только в `class.php`. В `.parameters.php`, `.description.php`, `template.php` и `result_modifier.php` его не добавляют: языковые файлы загружает ядро.
3. `.parameters.php` описывает весь список параметров: собственные, унаследованные, `CACHE_TIME` и `CACHE_GROUPS`. Параметр, используемый в `class.php`, не может отсутствовать в `.parameters.php`.
4. Каждый дочерний `.parameters.php` содержит полный список параметров самостоятельно. Подключение общего `parameters_helper.php` — ошибка.
5. Наследование оформляют только в `class.php` через `CBitrixComponent::includeComponentClass('vendor:main.list')`. `require_once` с относительным путем к классу родителя — ошибка.
6. В `template.php` данные выводят напрямую из `$arResult`. Переменные-переименования вида `$name = $arResult['NAME']` не создают. Локальные переменные допустимы для счётчиков, буферов, вычисляемых значений и часто повторяющихся глубоких ключей.
7. `require`/`include` в `template.php` допустимы только для общих или повторяющихся блоков верстки. Подключать так классы компонентов и родительские классы нельзя.
8. JS компонента: `script.js` с `BX.namespace()` и классом `BX.Project.*`, инициализация в `template.php` через `BX.ready()` и `Json::encode($config)`. `component_epilog.php` — только исключение, когда конфигурацию нужно пересчитать после кеша.

---

## Правила проектирования модулей

Полные правила и примеры — `docs/modules/architecture/module-conventions.md`.

1. Собственный модуль имеет идентификатор `vendor.module` и namespace `Vendor\Module`. Модуль без точки ядро относит к `Bitrix\Name`.
2. Классы лежат в `lib/`, один класс — один файл. Автозагрузка работает по namespace: `include.php` для классов не создают, классы вручную не подключают.
3. `.settings.php` содержит только сервисы и статические настройки, без `Loader::includeModule`, запросов и записи в БД.
4. `lib/Config.php` — единая точка чтения параметров. Бизнес-код не вызывает `Option::get()` напрямую.
5. `default_option.php` задает значения по умолчанию, `options.php` — пользовательские настройки, права и валидацию.
6. Модуль регистрируют до `InstallDB`. Установка разделена на `InstallDB`, `InstallEvents`, `InstallAgents`, `InstallFiles`, `InstallMailEvents`, `InstallMailEventsMessage`, `InstallUrlRule`, `InstallUserGroups`.
7. ORM-таблицы создают только при отсутствии. При наличии сущностей удаление двухшаговое: вопрос «Оставлять ORM-таблицы?», `savedata=Y` сохраняет таблицы.
8. Агенты лежат в `lib/Agent/`, класс имеет `public static function run(): string`, зависимости получает через `ServiceLocator`, настройки — через `Config`.
9. Установка файлов — через `CopyDirFiles` из `install/admin`, `install/themes`, `install/components`; родительский namespace компонентов не удаляют.
10. Внутренняя архитектура `lib/` свободная. Обязательны только `lib/Config.php` и `lib/Agent/*`.

---

## Шаблоны: краткие правила

Полные правила и примеры — `docs/cms-basics/site-templates/template-conventions.md`.

1. CSS/JS подключают только через `Bitrix\Main\Page\Asset::getInstance()->addCss()` / `addJs()`. Прямые `<link>` и `<script src>` в шаблоне не используют.
2. Скрипт, выведенный через `Asset` в `<head>`, инициализирует DOM-зависимую логику по `DOMContentLoaded`.
3. Языковые фразы: `Loc::getMessage()` выводят напрямую в разметке. В `header.php`, `footer.php` и других файлах шаблона сайта вызывают `Loc::loadMessages(__FILE__)`. В шаблонах компонентов `Loc::loadMessages()` не вызывают: ядро загружает `lang/<lang>/template.php`. Не создавать `$getMessage()`, не сохранять фразы в промежуточные переменные и не оборачивать сообщения в `htmlspecialcharsbx()`.
4. Сырые динамические данные экранируют `htmlspecialcharsbx()` прямо в шаблоне при выводе. Не создают экранированные копии в `result_modifier.php` или `class.php` ради этого: это лишняя подготовка и память. Если компонент уже вернул готовый HTML или экранированное значение (например, системный компонент или поле `*_HTML`), повторно его не экранируют. `Loc::getMessage()` повторно не экранируют: языковой файл — доверенный источник. `Bitrix\Main\Text\HtmlFilter` в шаблонах проекта не используют.
5. Каждую включаемую область подключают отдельным вызовом `bitrix:main.include`; обёртки вида `$includeArea()` не используют.
6. В файлах включаемых областей нет `B_PROLOG_INCLUDED` и `die()`: проверка пролога мешает редактированию через визуальный редактор. В файлах меню и другом исполняемом коде проверку оставляют.
7. `template.php` только выводит. В начале `template.php`, `result_modifier.php` и `component_epilog.php` ставят проверку `B_PROLOG_INCLUDED`. Фильтрация, группировка и изменение `$arResult` — в `result_modifier.php`. Данные выводят напрямую из `$arResult`, переменные-переименования не создают.
8. В файлах шаблона (`template.php`, `section.php`, `result_modifier.php`, `component_epilog.php`) не используют статические функции и замыкания (`static function`, `static fn`, `function`, `fn`) — ни для вывода, ни для callback-ов, сортировки или подготовки. Подготовка данных — в `result_modifier.php` обычными циклами и `array_multisort`. Также запрещён альтернативный синтаксис (`foreach (...): ... endforeach;`, `if (...): ... endif;`). Только обычные блоки `{}`.
9. Тип меню выбирают по смыслу. Если один пункт в разных меню должен иметь разную вложенность, заводят разные дочерние типы (`left`, `submenu`).
10. Шаблон `main.site.selector` использует поля `$arResult['SITES']` (`LANG`, `DIR`, `DOMAINS`, `CURRENT`, `NAME`), а ссылку собирает из `DOMAINS` + `DIR`, как штатные шаблоны.

---

## Как найти нужный документ

Документация — единственный обязательный слой. Скиллы (`bitrix-agent-skills`) необязательны: они ссылаются на те же файлы и служат только для маршрутизации.

Порядок поиска:

1. Таблица ниже — стартовый документ по типу задачи.
2. `llms.txt` — кураторская карта ключевых документов.
3. `llms-full.txt` — полная карта всех 1200 документов по категориям.
4. Секция `## Границы` найденного документа — что он не покрывает и куда идти дальше.
5. Секция `## Как выбрать` — развилка между API внутри темы.
6. Соседние документы из `## Связанные разделы`.

| Задача | Стартовый документ | Не открывать |
|---|---|---|
| ORM: сущности, `getMap()`, связи | `docs/orm/orm-concepts/orm-and-entities.md` | `docs/modules/catalog/` |
| Выборка, фильтр, пагинация | `docs/orm/querying-data/getlist-basics.md` | `docs/database/` |
| Товары, цены, остатки, SKU | `docs/modules/catalog/overview.md` | `docs/orm/` |
| Заказы, корзина, оплата, отгрузка | `docs/modules/sale/overview.md` | `docs/orm/`, `docs/modules/catalog/` |
| CRM: объекты, стадии, права | `docs/modules/crm/overview/what-is-crm.md` | `docs/orm/`, `docs/modules/sale/` |
| HL-блоки и справочники | `docs/modules/highloadblocks/overview.md` | `docs/orm/` |
| Соединение, транзакции | `docs/database/transactions.md` | `docs/orm/` |
| Прямые SQL-запросы и `Connection` | `docs/database/query-execution/select-queries.md` | `docs/orm/` |
| Кеш, теги, композит | `docs/performance/caching/overview.md` | — |
| Контроллеры, роутинг, запрос и ответ | `docs/framework/controllers/controller-basics.md` | `docs/orm/` |
| Команды, `CommandInterface` | `docs/framework/commands/overview.md` | `docs/orm/` |
| Модули: namespace, `.settings.php`, установка, агенты | `docs/modules/architecture/module-conventions.md` | `docs/orm/` |
| Шаблон сайта | `docs/cms-basics/site-templates/overview-and-structure.md` | `docs/framework/` |
| Меню, включаемые области, навигация | `docs/cms-basics/menu/overview-and-types.md` | — |
| Пользователи и группы | `docs/cms-basics/users/overview.md` | `docs/security/` |
| XSS, SQLi, CSRF, 2FA, сканер | `docs/security/xss.md` | — |
| Поиск и индексация | `docs/modules/search/overview.md` | — |
| Pull, push, подписки | `docs/modules/pull/push/overview.md` | — |
| UI-компоненты `BX.*` и `ui.*` | `docs/ui/main/grid.md` | `docs/framework/` |
| Даты и время | `docs/advanced/datetime/datetime-class.md` | — |
| Исходящие HTTP-запросы | `docs/advanced/http-client/configuration.md` | — |
| Логирование | `docs/advanced/logger/overview-and-loggers.md` | — |
| Архитектура и жизненный цикл запроса | `docs/framework/architecture/principles-and-mvc.md` | — |

При конфликте приоритет такой: **`AGENTS.md` → `docs/` → `SKILL.md`**. Скилл маршрутизирует и напоминает правила, но факты и примеры берутся из `docs/`.

## Ссылки и размещение

Документация обязательна и самодостаточна. Скиллы — необязательный производный слой: они собираются из `docs/` и без него не имеют смысла.

**Документация — `bitrix-agent-doc`:**

- `docs/` — 1200 документов;
- `AGENTS.md` — этот файл;
- `AUTHORING.md` — стандарт документа: обязательные секции и критерии готовности;
- `llms.txt` — кураторская карта (~130 ключевых документов);
- `llms-full.txt` — полная карта всех документов по категориям;
- `tools/` — `validate_docs.py`, `build_llms_full.py`, `apply_sections.py`.

Ссылка `@docs/<путь>` означает `<корень проекта>/docs/<путь>`.

**Скиллы — `bitrix-agent-skills`:**

- `skills/<id>/SKILL.md` — 16 скиллов;
- `llms.txt` — индекс скиллов;
- `README.md` — установка и совместимость.

Скиллы устанавливаются в `<корень проекта>/.opencode/skills/<id>/SKILL.md`. Внутри скилла ссылки заданы относительно файла: `../../../docs/<путь>` — это `<корень проекта>/docs/<путь>`.

**Запуск OpenCode.** Рабочая директория — корень проекта, где лежат `docs/`, `AGENTS.md`, `llms.txt` и `.opencode/skills/`. Код приложения может быть рядом (`bitrix/`, `local/`, `upload/`) или в подпапке (`app/bitrix`, `app/local`). `AGENTS.md` в корне подхватывается автоматически; `opencode.json` для скиллов не нужен, если они лежат в `.opencode/skills/`.

## Структура документа

Обязательные секции: `## Описание`, `## Границы`, `## Чек-лист`, `## Связанные разделы`. Секция `## Как выбрать` добавляется при реальной развилке из двух и более вариантов. Секция `## Исключения и legacy` — когда у правила есть легальное отступление.

`## Границы` идет сразу после `## Описание` и содержит три пункта: что покрывает, что не покрывает, куда идти вместо этого. `## Чек-лист` идет перед `## Связанные разделы` и содержит 4–6 вопросов с ответом «да/нет».

Полный стандарт и примеры — `AUTHORING.md`.

## Версионирование и релиз

- Версия — SemVer в git-теге. `patch` — исправления формулировок и примеров; `minor` — новые документы и секции; `major` — смена структуры корпуса или путей.
- Перед релизом обязательны: `python3 tools/validate_docs.py --strict` без ошибок и пересборка `python3 tools/build_llms_full.py`.
- Число документов в `llms-full.txt` должно совпадать с числом файлов в `docs/`.
- Переименование или перенос документов — только в `major`: на пути ссылаются `AGENTS.md`, `llms.txt`, `llms-full.txt` и внешние скиллы.
- В описании релиза перечисляют: число документов, новые документы, изменения структуры.

## Проверка перед коммитом

```bash
python3 tools/validate_docs.py
python3 tools/validate_docs.py --strict
python3 tools/build_llms_full.py
```
