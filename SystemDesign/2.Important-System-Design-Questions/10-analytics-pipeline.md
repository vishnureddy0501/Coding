# 10 — Track Feature Usage with Amplitude ★★★★

This lesson uses the existing `ui-aviso-cdn` frontend as the example. Your goal is simple:

> Know which Aviso features users open and use the most.

You do **not** need to build an analytics pipeline, warehouse, Kafka, or custom backend tables for this.

## Before starting: what is an SDK?

**SDK** means **Software Development Kit**. In simple terms, it is a package written by another company that gives your code ready-made functions for using their service.

```text
Without SDK: your Vue code manually creates HTTP requests to Amplitude.
With SDK:    your Vue code calls amplitude.track(...); the package sends the request.
```

The `ui-aviso-cdn` frontend has already installed Amplitude's browser SDK:

```text
@amplitude/analytics-browser
```

It is called a **browser SDK** because it runs inside the user's browser, alongside the Vue application. It handles sending/batching events and browser context such as session/device information.

## 1. Why Amplitude?

Amplitude receives small user-activity events and shows charts such as:

```text
Which features have the most unique users this week?
How often is Deals Grid export used?
Which tenants use MIKI most?
Do managers use Forecast more than reps?
```

It is not a source of truth and should not decide product behaviour. It is only for understanding usage.

## 2. How it already works in `ui-aviso-cdn`

The existing code already has one shared tracker:

```text
Vue component / Vuex action
        ↓ this.recordEvent(...)
analytics/actions.analytics.js
        ↓ Amplitude Browser SDK
/analytics/track/httpapi
        ↓
Amplitude dashboard
```

The important file is:

```text
Desktop/ui-aviso-cdn/src/vuex/modules/analytics/actions.analytics.js
```

It does three useful things:

1. Initializes Amplitude once for the logged-in user.
2. Identifies the user and tenant.
3. Provides `recordEvent(...)`, which all Vue components can call.

This is the right basic structure. Feature components should call the shared `recordEvent` helper, not call the Amplitude SDK directly.

## 3. Frontend vs backend: what you need

For **feature-usage tracking**, the frontend is enough in most cases.

```text
User opens/clicks/uses a feature
        ↓
Vue component calls recordEvent
        ↓
Amplitude counts usage
```

Examples:

```text
Deals Grid opened
Deals Grid export clicked
Forecast writeback clicked
MIKI query sent
Trend filter applied
```

Use backend tracking only when you specifically want to know whether an action **really succeeded** after the API/database work:

```text
Frontend: export_clicked
Backend:  export_completed
```

For your current goal—“which features users use most?”—focus on frontend events. Do not complicate it with backend events initially.

## 4. Keep one simple event format

Instead of many inconsistent names such as:

```text
Deals Grid | Settings | Export
DealsGrid|Writeback
Trend | Filter | Series Toggle
```

use one common event and clean properties:

```js
recordEvent({
  eventName: 'feature_used',
  data: {
    module: 'deals',
    feature: 'deals_grid',
    action: 'export',
    route_name: 'deals'
  }
});
```

Then Amplitude can group one event by `feature`, `action`, `module`, tenant, or user role.

```text
Event name: feature_used

Properties:
module      → deals | forecast | miki | trend
feature     → deals_grid | writeback | query | filter
action      → opened | clicked | applied | exported | submitted
route_name  → current Vue route
```

This is easier to maintain than creating a new event name for every button.

## 5. What should you track?

Track a feature only when the product team could use the result to make a decision.

| User activity | Event properties |
| --- | --- |
| User opens Deals Grid | `module: deals`, `feature: deals_grid`, `action: opened` |
| User exports from Deals Grid | `module: deals`, `feature: deals_grid`, `action: exported` |
| User applies Forecast writeback | `module: forecast`, `feature: writeback`, `action: submitted` |
| User sends a MIKI query | `module: miki`, `feature: query`, `action: submitted` |
| User changes a Trend filter | `module: trend`, `feature: filter`, `action: applied` |

Do not track every hover, mouse movement, keystroke, or unimportant button. That adds cost and noise without teaching you anything useful.

## 6. Common data sent with every event

Your current tracker already has useful context such as route, tenant, and role. Keep only the minimum needed:

```text
User identity:     internal user ID
User property:     role
Group property:    tenant / org ID
Event properties:  module, feature, action, route_name
Environment:       production / staging
```

Use a stable internal user ID as the Amplitude user ID. Avoid using email as the primary analytics identity.

Do not send:

```text
email, full name, API tokens, passwords,
raw MIKI questions, contact/deal names, or customer data
```

For usage analytics, IDs and small categories are enough. For example, send `feature: query`, not the user’s actual MIKI query text.

## 7. What you configure once

### Frontend setup

```text
1. Add Amplitude project API key to app configuration.
2. Initialize Amplitude after current user/session is available.
3. Identify user ID, role, and tenant once after login.
4. Use the shared recordEvent helper in selected features.
5. Reset identity when user logs out.
```

The current Vuex analytics module already initializes the Amplitude Browser SDK, batches events, and sends them through `/analytics/track/httpapi`. Keep that central module as the one place responsible for setup. Amplitude’s browser SDK supports custom events and properties. [Amplitude Browser SDK](https://www.amplitude.com/docs/sdks/analytics/browser/browser-sdk-2)

## 8. How to see “most used features” in Amplitude

Create one chart:

```text
Event:        feature_used
Measure:      unique users       (answers: how many people use it?)
Group by:     feature
Date range:   last 7 or 30 days
Filter:       environment = production
```

Create a second chart:

```text
Event:        feature_used
Measure:      event totals       (answers: how often is it used?)
Group by:     feature
```

Use **unique users** to find broad adoption. Use **event totals** to find frequent/repeated usage. Break down by `tenant` or `role` only when you have a clear question.

## 9. A tiny tracking plan

Before adding a new event, write one line in a small document:

```text
Feature: Deals Grid export
Question: How many users export Deals Grid data?
Event: feature_used
Properties: module=deals, feature=deals_grid, action=exported
Location: Export-success handler in Deals Grid UI
```

If there is no question you want to answer, do not add the event.

## 10. Your simple rule to remember

> Initialize and identify once after login. From selected Vue components, call the shared `recordEvent` helper only when a meaningful feature action happens. Send `module`, `feature`, and `action`; then create an Amplitude chart grouped by `feature` to see what users use most.
