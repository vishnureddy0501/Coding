# Aviso AI Project Interview Notes

Use this document to prepare explanations for the following projects and modules:

0. [Simple sales terms](#0-simple-sales-terms)
1. [Customer Success Intelligence](customer-success/customerSuccess.md#1-customer-success-intelligence)
2. [Product usage tracking](customer-success/customerSuccess.md#2-product-usage-tracking)
3. [Account health scoring](customer-success/customerSuccess.md#3-account-health-scoring)
4. [Support-ticket synchronization](customer-success/customerSuccess.md#4-support-ticket-synchronization)
5. [Deals module](#5-deals-module)
6. [Forecasting module](#6-forecasting-module)
7. [Deals versus Forecasting](#7-deals-versus-forecasting)

# 0. Simple Sales Terms

## Basic terms

| Term | Simple meaning |
|---|---|
| **CRM** | Software such as Salesforce that stores customer and sales information. |
| **Account** | A company that we are selling to or already work with. |
| **Lead** | A person or company that may be interested, but is not yet a confirmed sales opportunity. |
| **Opportunity / Deal** | A possible sale that the sales team is actively working on. Both words usually mean the same thing. |
| **Sales representative** | The salesperson who works on a deal. It is also shortened to **sales rep**. |
| **Deal owner** | The sales representative responsible for a particular deal. |
| **Deal amount** | The possible value of the sale. |
| **Revenue** | Money earned by the company from sales. |
| **Deal stage** | The current step of a deal, such as discovery, demo, negotiation, or closed. |
| **Close date** | The date on which the salesperson expects the deal to finish. |
| **Activity** | A sales action such as a call, email, meeting, or demo. |
| **Engagement** | How actively the customer is communicating or interacting with the sales team. |
| **Deal risk** | A warning that a deal may be delayed or lost. |
| **Stalled deal** | A deal that has not had meaningful progress for some time. |
| **WinScore** | An AI-generated score showing how likely a deal is to be won. A higher score generally means a better chance. |
| **Closed Won** | The customer agreed to buy, so the deal was successful. |
| **Closed Lost** | The customer did not buy, so the deal was unsuccessful. |

## Pipeline and forecasting terms

| Term | Simple meaning |
|---|---|
| **Sales pipeline** | All open deals that the sales team is currently working on. |
| **Pipeline movement** | Changes to deals, such as their amount, stage, close date, or status. |
| **Forecast** | An estimate of how much revenue is likely to close during a period. |
| **Forecast period** | The time covered by the forecast, usually a month or quarter. |
| **Forecast category** | A confidence label assigned to a deal, such as commit or best case. |
| **Commit** | Deals the sales team strongly believes will close during the current period. It is still a prediction, not a guarantee. |
| **Best case** | Deals that could close in the period if things go well, but are less certain than commit deals. |
| **Pipeline category** | Open deals that may close, but currently have lower confidence than best case or commit. |
| **Closed revenue** | Revenue from deals that are already won. |
| **AI forecast** | Revenue predicted by the system using deal data, activity, and historical patterns. |
| **Submitted forecast** | The revenue estimate manually provided by a sales representative or manager. |
| **Quota / Target** | The sales amount a person or team is expected to achieve. |
| **Quota attainment** | The percentage of the target already achieved. If the target is ₹1 crore and sales are ₹60 lakh, attainment is 60%. |
| **Pipeline coverage** | A comparison of open pipeline with the remaining target. For example, a ₹3 crore pipeline for a ₹1 crore target gives 3× coverage. It does not mean all ₹3 crore will close. |
| **Pacing** | Whether sales are progressing fast enough to meet the target by the end of the period. |

## Dashboard and data terms

| Term | Simple meaning |
|---|---|
| **Historical trend** | How a value changed over previous weeks, months, or quarters. |
| **Hierarchy** | The company reporting structure: sales representative → manager → region → organization. |
| **Roll-up** | Combining values from lower levels into a manager or company total. |
| **Drill-down** | Opening a total to see the teams, representatives, or deals behind it. |
| **Signal** | A useful clue, such as no recent meeting, a changed close date, or low customer engagement. |
| **Insight** | A meaningful conclusion created from one or more signals. |
| **System of record / Source of truth** | The main system where the official data is stored. In this case, it is usually the CRM. |
| **Writeback** | Updating CRM data from Aviso. Aviso sends the change back, and the CRM stores the official value. |

## One simple example

```text
Quarterly quota:              ₹1 crore
Already closed:               ₹40 lakh
Commit deals:                 ₹30 lakh
Best-case deals:              ₹20 lakh
Other open pipeline:          ₹50 lakh
```

- `₹40 lakh` is already won.
- The team is highly confident about the `₹30 lakh` commit amount.
- The `₹20 lakh` best-case amount may close if things go well.
- The remaining pipeline contains less-certain open deals.
- The forecast estimates the amount that will actually close; it does not simply add every number above.

## Short interview explanation

> A sales pipeline is the complete set of open deals. A forecast estimates how much revenue from those deals is likely to close in a month or quarter. Commit means the sales team is highly confident that those deals will close, while best case means they may close if things go well. Closed revenue has already been won, and quota is the sales target. Aviso analyzes these deals, activities, changes, and historical patterns to show risks and provide a more informed revenue forecast.

Customer Success details are now in [customer-success/customerSuccess.md](customer-success/customerSuccess.md).

# 5. Deals Module

## Simple definition

> The Deals module helps sales teams inspect individual opportunities, understand their health and progress, identify risks, and decide the next action required to move them toward closure.

## Interview-ready explanation

> At Aviso AI, I worked on the Deals module, which gives sales representatives and managers a centralized view of their sales opportunities.
>
> The module brings together CRM information such as account, deal owner, amount, stage, forecast category, expected close date, activities, engagement signals, and deal history. It helps users understand which deals are progressing normally, which are at risk, and which require immediate attention.
>
> Users can search, filter, sort, group, and configure their deal views. They can inspect an individual opportunity, review recent activity, identify changes in stage or close date, and take appropriate next actions. The platform can also surface intelligence such as deal risk, AI-generated WinScore, stalled opportunities, engagement signals.

>
> I contributed to frontend workflows, configurable data views, filters, analytics visualizations, API integration, performance improvements, and production issue resolution. I worked with Vue.js, Vuex, microfrontends, Express.js, Redis, and MongoDB.
>
> One important challenge was displaying a large and frequently changing collection of opportunities without slowing down the UI. We addressed this through techniques such as pagination or virtualization, optimized state updates, reusable components, lazy loading, and fewer unnecessary API requests and rerenders.

## Typical deal information

- Account and opportunity name
- Deal owner and sales team
- Deal amount
- Current stage
- Forecast category
- Expected close date
- Probability or AI WinScore
- Recent calls, meetings, and emails
- Customer engagement
- Deal risks and warnings
- Next steps
- Historical field changes

## Technical flow

```text
CRM and engagement data
          ↓
Backend synchronization and processing
          ↓
Deal intelligence and risk calculation
          ↓
Deals APIs
          ↓
Vue.js deal-list and detail views
          ↓
Sales representative or manager action
```

## My contribution

> My work focused on presenting complex deal data through usable and performant interfaces. I contributed to deal-list views, filtering, sorting, configurable columns, deal-detail workflows, analytics, and API integration.
>
> I also worked on production issues, customer-specific edge cases, and performance problems caused by large datasets or unnecessary component updates.

## Technical challenges

### Large datasets

>  processing the complete dataset on the client could make the screen slow. We used approaches such as server-side pagination, virtualized rows, debounced filters, efficient lookup structures, and loading only the data needed for the current view.

### Dynamic configuration

> Different customers and roles could require different fields and views. We therefore needed configurable columns, filters, and permissions without creating a separate implementation for every customer.

### Data consistency

> Deal data could change in the CRM or through another application workflow. The UI needed to display the latest information while preventing conflicting or stale updates.

---

# 6. Forecasting Module

## Simple definition

> The Forecasting module helps revenue teams predict how much business will close, understand the deals behind that prediction, and compare salesperson judgment with AI-driven estimates.

## Interview-ready explanation

> At Aviso AI, I worked on the Forecasting module, which helps sales representatives, managers, and revenue leaders estimate how much revenue is likely to close during a selected period.
>
> The module combines opportunity data, sales-representative submissions, historical trends, pipeline movement, and AI predictions. It presents forecast values at different hierarchy levels, such as representative, manager, region, team, and organization.
>
> A representative can submit a forecast based on the deals they expect to close. Managers can review those submissions, inspect the underlying opportunities, compare human judgment with AI predictions, and roll the values up through the organizational hierarchy.
>
> The module commonly presents categories such as commit, best case, pipeline, and closed. It can also show quota attainment, pipeline coverage, changes from previous submissions, pacing, and the deals affecting the forecast.
>
> I contributed to forecasting interfaces, hierarchical data views, analytics visualizations, configurable tables, API integration, and performance improvements. I also worked on production issues and helped make the codebase more modular through microfrontends and the Vue 2-to-Vue 3 migration.
>
> A major challenge was presenting aggregated data across multiple hierarchy levels while allowing users to drill down to individual deals. We had to manage large datasets, complex filters, permissions, and forecast changes without losing context.

## Common forecast categories

The exact categories vary by organization:

- **Closed:** Revenue already won during the period
- **Commit:** Deals the sales team strongly expects to close
- **Best case:** Revenue that may close under favorable conditions
- **Pipeline:** Relevant open opportunities
- **AI forecast:** A system-generated prediction based on deal and historical signals

## Hierarchy and drill-down

```text
Organization forecast
        ↓
Region or business unit
        ↓
Sales manager
        ↓
Sales representative
        ↓
Individual deals
```

A senior leader can start from the organization forecast and drill down to the individual opportunities causing a change.

## Conceptual example

```text
Closed revenue       = ₹40 crore
Committed revenue    = ₹25 crore
Best-case revenue    = ₹15 crore
Remaining pipeline   = ₹30 crore
```

These values answer different questions:

- What has already closed?
- What is the team confident about?
- What could close under favorable conditions?
- What additional pipeline is available?
- What does the AI predict from current evidence?

Do not imply that the final forecast is calculated by simply adding these categories. Actual forecast logic varies by customer and model.

## Forecast-submission flow

```text
Sales representative reviews deals
                ↓
Representative submits forecast
                ↓
Manager reviews submission
                ↓
Manager adjusts or rolls up forecast
                ↓
Regional and organizational aggregation
                ↓
Leadership compares human and AI forecasts
```

## My contribution

> I worked on frontend features for displaying and managing forecast data, including hierarchical tables, filters, summary metrics, charts, drill-down interactions, configurable views, and forecasting API integration.
>
> I also helped improve performance by reducing unnecessary rendering, optimizing data transformations, applying lazy loading and code splitting, and investigating slow APIs or large payloads.

## Technical challenges

### Hierarchical aggregation

> A forecast screen must display values at different levels while keeping parent totals consistent with child data. Changes at the representative or deal level may affect manager and organizational totals.

### Human versus AI values

> The interface must clearly distinguish user-submitted forecasts from AI predictions. Users should understand which value they entered, which value the system predicted, and which deal-level signals explain the difference.

### Historical comparison

> The module may compare the current forecast with previous weeks or quarters. This requires preserving forecast snapshots and aligning data across different time periods.

### Permissions

> A representative generally sees their own scope, while managers and leaders require visibility into larger parts of the hierarchy. Frontend visibility and backend authorization must both enforce this correctly.

---

# 7. Deals versus Forecasting

| Deals module | Forecasting module |
|---|---|
| Focuses on individual opportunities | Focuses on expected revenue |
| Inspects deal health and activity | Estimates period-level outcomes |
| Answers, “What is happening with this deal?” | Answers, “How much are we likely to close?” |
| Shows risks, engagement, and next actions | Shows commit, best case, attainment, and AI prediction |
| Primarily operational | Primarily planning and decision-oriented |
| Starts at the deal level | Starts with roll-ups and drills down to deals |

## Combined interview answer

> At Aviso, Deals and Forecasting are closely connected.
>
> The Deals module helps users understand and act on individual sales opportunities. It provides information such as deal stage, amount, close date, activity, engagement, risk signals, and recommended actions.
>
> The Forecasting module aggregates those opportunities across representatives, managers, regions, and the overall organization to estimate expected revenue. It allows leaders to compare submitted forecasts with AI predictions and drill down to the individual deals responsible for forecast changes.
>
> I contributed to frontend workflows, configurable tables, filtering, drill-down experiences, analytics visualizations, API integration, performance optimization, and production issue resolution across these modules.

## Easiest way to remember the distinction

> **Deals explains the health of each opportunity. Forecasting explains the expected revenue produced by the complete set of opportunities.**

---

# Final Preparation Checklist

Before using these answers in an interview, replace generic statements with verified details from your work:

- Which screens or components did you personally own?
- Which APIs did you integrate or develop?
- What data volume did the module handle?
- What was the exact performance problem?
- How did you measure the improvement?
- Which production incident did you resolve?
- Which identifiers were used in the real integration?
- Were webhooks, polling, queues, or scheduled jobs actually used?
- Was the health score rule-based, model-based, or both?
- Which parts belonged to another team?

When you did not own an implementation, say:

> I did not directly own that part, but my understanding of the system flow is...
