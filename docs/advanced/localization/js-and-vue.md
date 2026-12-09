---
title: "Локализация в JavaScript и Vue"
description: "Передача фраз из PHP в клиентскую часть: BX.message в JavaScript и $Bitrix.Loc в компонентах BitrixVue 3, включая getFilteredPhrases."
ai_summary: "В JavaScript доступна функция BX.message() для получения и добавления фраз. В BitrixVue 3 используется $Bitrix.Loc.getMessage(), getMessages() и setMessage(). Для сотен фраз применяют вычисляемое свойство с BitrixVue.getFilteredPhrases()."
tags: [bitrix, localization, javascript, vue, bitrixvue, i18n]
---

# Локализация в JavaScript и Vue

## Описание

Bitrix Framework поддерживает локализацию не только в PHP, но и в клиентской части: в JavaScript и компонентах на BitrixVue. Система автоматически передает необходимые языковые фразы из PHP в JavaScript-окружение.

В JavaScript-скриптах глобально доступна функция `BX.message`. Она предоставляет доступ к языковым сообщениям, которые система автоматически загружает на страницу.

## Границы

- Покрывает: `BX.message()` в JavaScript, `$Bitrix.Loc` в BitrixVue 3 (`getMessage()`, `getMessages()`, `setMessage()`), `BitrixVue.getFilteredPhrases()`.
- Не покрывает: языковые файлы и `Loc` в PHP, региональные настройки и `Culture`.
- Смежное — `@docs/advanced/localization/language-files.md`, `@docs/advanced/vue/bitrix-integration.md`.

## Как выбрать

- Нужна одна фраза — `BX.message('CODE')` или `$Bitrix.Loc.getMessage()`.
- Нужны сотни фраз с общим префиксом — `BitrixVue.getFilteredPhrases()`.

## Параметры

JavaScript:

- `BX.message('CODE')` — получить фразу по коду.
- `BX.message({ 'CODE': 'фраза' })` — добавить или перезаписать сообщения.

BitrixVue 3 (`$Bitrix.Loc`):

- `getMessage($name, $replacements)` — фраза по коду с заменами.
- `getMessages()` — объект со всеми фразами приложения.
- `setMessage($id, $value)` — установить одну фразу или объект фраз.

## Пример

JavaScript:

```javascript
// Получить текст фразы по ее коду
var buttonText = BX.message('BUTTON_SAVE');
```

```javascript
// Добавить новые фразы в общий набор
BX.message({
    'MY_NEW_GREETING': 'Привет!',
    'MY_NEW_LABEL': 'Метка'
});
// Теперь их можно получить
console.log(BX.message('MY_NEW_GREETING')); // Выведет: Привет!
```

```javascript
// Получение фразы
var buttonText = BX.message('BUTTON_SAVE');

// Использование с заменой, если шаблоны определены в PHP-файле
var welcomeText = BX.message('WELCOME_TEXT').replace('#NAME#', userName);
```

Vue — получение фразы:

```javascript
// В шаблоне
template: `<button>{{ $Bitrix.Loc.getMessage('UI_BUTTON_SAVE') }}</button>`

// С реактивной заменой
const Counter = {
    data()
    {
        return { counter: 0 }
    },
    created()
    {
        setInterval(() => this.counter++, 1000);
    },
    template: `
        {{ $Bitrix.Loc.getMessage('DEMO_COUNTER', {'#COUNTER#': this.counter}) }}
    `
};
```

Vue — все фразы и установка:

```javascript
// Получить все фразы в компоненте
created()
{
    const allMessages = this.$Bitrix.Loc.getMessages();
    console.log(allMessages);
}
```

```javascript
beforeCreate()
{
    // Установить одну фразу
    this.$bitrix.Loc.setMessage('DEMO_COUNTER', 'Счетчик: #COUNTER#');

    // Установить несколько фраз
    this.$bitrix.Loc.setMessage({
        DEMO_COUNTER: 'Счетчик: #COUNTER#',
        DEMO_PHRASE_2: 'Фраза 2',
    });
}
```

В хуке `beforeCreate` обращайтесь к интеграционным методам через `this.$bitrix` с маленькой буквы, а не через `this.$Bitrix`.

Оптимизация для сотен фраз:

```javascript
import { BitrixVue } from 'ui.vue3';

const MyComponent = {
    computed: {
        localize()
        {
            // Возвращает все фразы с префиксом 'MYCOMP_'
            return BitrixVue.getFilteredPhrases('MYCOMP_');
        }
    },
    template: `
        <div>
            <h1>{{ localize.MYCOMP_TITLE }}</h1>
            <p>{{ localize.MYCOMP_DESCRIPTION }}</p>
        </div>
    `
};
```

`BitrixVue.getFilteredPhrases($phrasePrefix, $phrases)` возвращает фразы с заданным префиксом. Префиксом может быть массив, например `['PREFIX_1', 'PREFIX_2']`. Параметр `$phrases` по умолчанию — `BX.message`; для внешнего виджета нужно передать контекст компонента `this`. Подход снижает нагрузку при рендеринге, так как обращение к фразам происходит как к статическим свойствам объекта.

## Чек-лист

- [ ] Фразы в JavaScript берутся через `BX.message()` или `$Bitrix.Loc`, а не хардкодятся?
- [ ] В `beforeCreate` используется `this.$bitrix` с маленькой буквы?
- [ ] Для большого набора фраз применен `BitrixVue.getFilteredPhrases()` с префиксом?
- [ ] Замены во фразе выполняются параметрами `getMessage()`, а не конкатенацией?

## Связанные разделы

- @docs/advanced/localization/language-files.md — языковые файлы и `Loc`.
- @docs/advanced/vue/bitrix-integration.md — интеграция Vue с Bitrix Framework.
