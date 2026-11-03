# Customer Success — Project Interview Notes

Customer Success Managers use product usage, account health, support tickets, and engagement data to understand customer risk.

Shared sales terminology and Deals/Forecasting notes remain in [project.md](../project.md).

# 1. Customer Success Intelligence

## Interview-ready explanation

> At Aviso AI, I worked on a Customer Success Intelligence platform designed to help Customer Success Managers monitor customer health and manage accounts proactively.
>
> Customer information—such as product usage, support tickets, engagement activities, account details, and business metrics—often exists across multiple systems. The platform brings this information into a unified dashboard so CSMs can understand account health, identify risk, and prioritize customer engagement.

## My role

> My responsibility was to develop and integrate end-to-end features across dashboards, account management, ticket tracking, search, filtering, configurable views, data visualization, API integration, access control, and performance optimization.

## High-level technical flow

Backend services collect information from internal and external sources, normalize it, and expose application-oriented APIs. The frontend presents this information through account summaries, KPIs, tables, charts, and activity views.

```text
Product telemetry, CRM, support and engagement data
                         ↓
              Backend services and APIs
                         ↓
             Aggregation and normalization
                         ↓
                  Frontend state
                         ↓
          KPIs, tables, charts and account views
                         ↓
            Customer Success Manager action
```

Independent datasets can be loaded in parallel. Each dashboard section should have its own loading and error state so one slow service does not block the entire page.

## Main challenge

> One of the main challenges was presenting data from multiple sources while keeping the dashboard accurate and responsive. Different services could have different response times, formats, or missing data.
>
> We handled this through clear API contracts, normalized response models, parallel loading of independent data, section-level loading and error states, fewer duplicate requests, and optimization of expensive tables and visualizations.

---

# 2. Product Usage Tracking

## What is measured?

Product usage tells a Customer Success Manager whether a customer is actively using the product.

We mainly track:

- Number of active users
- Number of logins
- Important features used
- Number of actions completed
- Last activity date
- Whether usage is increasing or decreasing

## How is it tracked?

When a user performs an important action, the frontend or backend records an event.

For example, when a user submits a forecast:

```json
{
  "accountId": "account_245",
  "userId": "user_891",
  "eventName": "forecast_submitted",
  "timestamp": "2026-09-21T08:30:00Z"
}
```

The `accountId` tells us which customer performed the action. The `userId` tells us which user performed it.

## Simple flow

```text
User performs an action
        ↓
Application records the event
        ↓
Backend stores and processes usage events
        ↓
Events are grouped by customer account
        ↓
Daily or weekly metrics are calculated
        ↓
Customer Success dashboard displays the metrics
```

For example, the backend can calculate this account summary:

```json
{
  "accountId": "account_245",
  "weeklyActiveUsers": 84,
  "totalLogins": 310,
  "forecastsSubmitted": 46,
  "usageTrend": "decreasing",
  "lastActivityAt": "2026-09-21T08:30:00Z"
}
```

The frontend receives this summarized data and displays it using KPIs, tables, and charts. It does not process all raw events in the browser.

## Why is this useful?

A Customer Success Manager can use these metrics to identify:

- Customers who are actively using the product
- Customers who are not adopting important features
- Accounts whose usage is decreasing
- Customers who may require training or support
- Accounts that may be at risk of churn

## Interview answer

> We tracked important user actions such as logins, feature usage, and completed workflows. Each action was recorded with the account, user, action name, and timestamp.
>
> The backend grouped these events by customer account and calculated daily or weekly metrics such as active users, login count, feature adoption, last activity, and usage trend. The Customer Success dashboard displayed the summarized metrics through KPIs and charts. These metrics also helped Customer Success Managers identify low-adoption or at-risk accounts and could be used as inputs to the account health score.

---

# 3. Account Health Scoring

## Definition

An account health score is a number between 0 and 100 that represents the overall condition of a customer account.

It helps a Customer Success Manager quickly identify:

- Healthy customers
- Customers who need attention
- Customers who may be at risk

## Main inputs

Use four simple categories. Give each category its own score between 0 and 100.

| Category | What it measures |
|---|---|
| Product usage | Active users, important features used, and usage trend |
| Support | Open tickets, critical tickets, and unresolved-ticket age |
| Engagement | Meetings, emails, responses, and recent customer activity |
| Sentiment | Survey results, customer feedback, or CSM assessment |

## Simple calculation

For a simple example, give every category equal importance:

```text
Health score =
    Product usage score × 25%
  + Support score       × 25%
  + Engagement score    × 25%
  + Sentiment score     × 25%
```

Example:

```text
Product usage = 80
Support       = 60
Engagement    = 70
Sentiment     = 90

Health score = (80 + 60 + 70 + 90) / 4
             = 75
```

The account's health score is `75/100`.

## Health status

| Score | Status | Meaning |
|---:|---|---|
| 75–100 | Green | Healthy |
| 50–74 | Amber | Needs attention |
| 0–49 | Red | At risk |

These categories, weights, and ranges are examples. A real customer may configure different weights. For example, one customer may give product usage 40% importance and support only 20%.

If one category has no data, do not automatically give it zero. Mark it as unavailable or calculate the score using only the available categories.

## Simple flow

```text
Collect product, support, engagement and sentiment data
                         ↓
Calculate a score for each category
                         ↓
Apply configured weights
                         ↓
Calculate final score from 0 to 100
                         ↓
Display Green, Amber or Red status
```

## Interview answer

> The account health score is a value between 0 and 100 that shows the overall condition of a customer account. We calculate separate scores for product usage, support, engagement, and customer sentiment.
>
> We combine those category scores using configured weights and map the final value to Green, Amber, or Red. The dashboard also shows the individual category scores so the CSM can understand why an account is healthy or at risk and decide what action to take.

---

# 4. Support-Ticket Synchronization

Support tickets may originate in systems such as Zendesk, Jira Service Management etc.

### Short version

> We collect product-usage metrics, combine them with support, engagement, and sentiment scores to calculate account health, and synchronize support tickets from external systems. This gives Customer Success Managers one place to understand customer activity and risk.

---

Related notes: [Analytics pipeline](analyticsBackendArchitecture.md), [Zoom engagement](customerEngagementTracking.md), [Support-ticket sync](supportTicketSync.md).
