# 13 — Internationalization (i18n) and Currency in Aviso ★★★

## 1. Two different problems

| Topic | Meaning |
| --- | --- |
| Internationalization / **i18n** | Make UI text, dates, and numbers work for different languages/locales. |
| Currency handling | Store, convert, and display money correctly. |

They are related in the UI, but they are not the same.

```text
A user can prefer English (`en-US`) while viewing a USD deal.
A user can prefer French (`fr-FR`) while viewing an INR deal.
Locale decides display style; currency code decides the money unit.
```

## 2. What Aviso already has

The frontend already uses Vue I18n:

```text
src/i18n/index.js       → creates VueI18n with locale = en, fallback = en
src/i18n/messages.js    → English UI text grouped by keys
```

It also has shared currency logic:

```text
src/utils/utils.currency.js       → symbols, conversion/display helpers
src/utils/utils.filters.js        → formatBasedOnType(...)
src/components/mixins/money-modes.js → short / long display preference
Vuex app/forecast getters         → tenant currency, exchange rate, currency factor
```

The key lesson: do not add translation strings or money formatting separately inside every Vue component. Use these shared layers.

## 3. i18n: how visible text should work

Avoid this:

```js
buttonLabel = 'Export Deals';
```

Use a stable key instead:

```text
deals.export = "Export Deals"
```

Then the component asks i18n for that key. When another language is added, the code stays unchanged:

```text
en.deals.export = "Export Deals"
fr.deals.export = "Exporter les opportunités"
```

### Rules that keep translations manageable

- Use meaningful, nested keys: `deals.export`, `forecast.submit`, `common.cancel`.
- Reuse common keys such as `common.save`, `common.cancel`, `common.retry`.
- Use interpolation for dynamic values: `"Hello, {name}"`; do not build translated sentences by concatenating strings.
- Keep stable API values/enums in English code form, for example `status = "closed"`; map them to translated labels in UI.
- Backend returns error **codes** such as `EXPORT_NOT_READY`; frontend maps them to a translated message. Do not make backend return UI sentences.

## 4. Locale, date, and number formatting

Do not manually build dates or add commas/symbols in components.

```text
Locale en-US:  1,234.56     Dec 31, 2026
Locale de-DE:  1.234,56     31. Dez. 2026
```

Use one shared formatting helper based on the active locale. The browser's `Intl` APIs can format dates and numbers correctly for a locale.

```js
new Intl.NumberFormat(locale).format(1234.56);
new Intl.DateTimeFormat(locale, options).format(date);
```

Store timestamps in UTC in the backend; display them in the user’s configured timezone. A language choice does not automatically choose a timezone.

## 5. Currency: store correctly first

A money value always needs both an amount and ISO currency code:

```text
amount: 12500.50
currency_code: USD
```

Never store only `$12,500.50`. `$` can mean USD, CAD, AUD, and other currencies.

For values your backend owns (billing, payments, internal calculations):

```text
Use Decimal / fixed precision in backend and database.
Do not use JavaScript floating-point values as the source of truth.
Store currency_code with every amount.
```

For Aviso CRM/deal data, keep the original CRM amount and its original currency. The original value must never be changed just because a tenant chooses a different display currency.

## 6. Aviso display-currency flow

```text
CRM deal
  amount = 100,000
  currency = EUR
        ↓
Backend/config provides tenant reporting currency + exchange rate
        ↓
Frontend formats the selected amount using shared money helper
        ↓
User sees short ($100K) or long ($100,000) format preference
```

In the current code, `getAppCurrency(...)` provides currency information such as symbol/exchange rate, and `utils.currency.js` plus `formatBasedOnType(...)` are reused across deals, forecasts, charts, and reports.

### Rules for conversion

```text
Original amount + original currency = immutable business value
Exchange rate + rate date/source     = conversion data
Display currency                     = user/tenant presentation choice
```

- Define one trusted exchange-rate source and refresh schedule in the backend.
- Store the rate and date used for any important historical snapshot/report.
- Do calculations/conversion rules in backend or one shared domain layer, not differently in multiple Vue components.
- Frontend formats the final amount; it should not become the source of financial truth.

## 7. Short and long money formats

Aviso already supports a display preference:

```text
short → $10K
long  → $10,000
```

This changes only presentation. It must not change stored values, currency code, exchange rate, or calculations.

Use full/long format in editable fields, exports, detailed tables, and places where clarity matters. Short format works for dashboard cards and chart labels.

## 8. Where code should go

```text
New UI text                 → src/i18n/messages.js
New language                → another messages object/file with same keys
Text display in component   → Vue I18n key, never hard-coded string

Currency display            → shared formatter/utils.currency.js
Tenant display currency     → existing config/Vuex getter
Exchange-rate business rule → backend/shared domain logic
```

Before adding a new amount field, ask:

```text
What is its original currency?
Is it only displayed, or also calculated/converted?
Which exchange rate/date is used?
Should it show short or long format?
```

## 9. Simple checklist

- Text visible to users comes from i18n keys.
- API uses stable codes/IDs; frontend translates labels/messages.
- Money always has an ISO currency code.
- Original amount remains unchanged.
- Exchange-rate source/date is clear for conversions.
- Components reuse shared formatters.
- Test English first, then add one additional language to find hard-coded strings and layout issues.

## Quick check

**Is currency determined by the user’s language?**  
No. Locale controls formatting style; currency code controls the money unit.

**Should a component manually add `$` to an amount?**  
No. Use the shared formatter with an explicit currency code/configuration.

**Why keep original amount and currency?**  
So later exchange-rate/display changes do not corrupt the real CRM value.
