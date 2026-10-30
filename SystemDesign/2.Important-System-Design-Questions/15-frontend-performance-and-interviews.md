# Frontend Performance: Measurement, Improvements, and Interview Answers

Use this when an interviewer asks: **“How did you improve frontend performance?”**

The strong answer is never just “I used lazy loading.” Say:

> **Problem → measurement → root cause → change → validation**

Only describe an improvement you actually made or can clearly defend. Do not invent a percentage.

## 1. What “slow” can mean

| User complaint | Likely area to inspect |
|---|---|
| App opens slowly | JS bundle, images, API requests |
| Deals page takes time after opening | API/data size, component rendering |
| Typing in a filter feels delayed | repeated API calls or expensive re-render |
| Large grid scrolls with lag | too many DOM rows/cells, layout and paint work |
| Dashboard/chart freezes after a filter | JavaScript calculation or chart re-render |

First separate **backend/API time** from **browser rendering time**. A fast API does not guarantee a smooth UI.

## 2. Chrome DevTools: the few tools you need

### A. Network tab — “Did the browser wait for data or files?”

1. Open DevTools → **Network**.
2. Turn on **Disable cache** while DevTools is open.
3. Reload the page or perform the slow action.
4. Check the waterfall, duration, response size, and whether the same request happens many times.

Use it for: slow initial load, slow filters, duplicate requests, large API responses, images, and JS bundles.

Example: If every character in a Deals search box sends a request, add a small debounce so it sends a request only after the user pauses typing.

### B. Performance tab — “What kept the browser busy?”

1. Open **Performance**.
2. Optionally choose **4× CPU slowdown** to make small delays easy to see.
3. Click Record, perform one action, then stop.
4. Look for long **Scripting**, **Rendering/Layout**, and **Painting** work in the timeline/flame chart.

Record one clear action at a time: open a Deal Grid, change a filter, scroll a large grid, open a chart, or save a writeback.

If JavaScript occupies the main thread for a long time, clicks and scrolling cannot respond until it finishes. If layout/paint is high, too much DOM or visual work is likely happening.

### C. Rendering tools — “Is scrolling or repainting the problem?”

Open DevTools command menu (`Cmd + Shift + P`) → **Show Rendering**.

- **FPS meter:** low FPS while scrolling means visible jank.
- **Paint flashing:** flashing parts are being repainted. If the whole grid flashes when one cell changes, inspect unnecessary parent/component updates.

### D. The three user-facing metrics

You do not need to memorize every metric.

| Metric | Simple meaning |
|---|---|
| **LCP** | When the main useful content becomes visible during load |
| **INP** | How quickly the UI responds after a click/type action |
| **CLS** | Whether the layout unexpectedly jumps |

For enterprise screens, an interaction trace for a large grid or dashboard is often more useful than only a homepage load score.

## 3. Practical workflow

```text
1. Reproduce with realistic data in dev/staging.
2. Record the same action before changing code.
3. Decide: network/API, JavaScript, DOM/layout, or paint?
4. Make one focused change.
5. Repeat the same recording and compare.
6. Verify feature behaviour and data are unchanged.
```

Keep the same browser, data volume, cache setting, and CPU throttle for before/after comparison.

## 4. Aviso-style examples

These are practical patterns for a data-heavy Vue application such as Aviso. Use an example in an interview only if it matches work you actually did.

### Example 1: Large Deals Grid

**Problem:** A large Deals Grid was slow to filter or scroll.

**How to investigate:**

- Network: Is the filter API slow, large, or called repeatedly?
- Performance: Does the main thread spend time rendering many rows/cells?
- Rendering: Does scrolling trigger heavy paint/layout work?

**Possible fixes:**

- Fetch data page by page; do not load every deal at once.
- Virtualize the grid: keep only visible rows in the DOM.
- Debounce text filters and cancel/ignore stale filter requests.
- Avoid recalculating expensive derived values for every cell on every update.
- Update only the changed row/cell instead of rebuilding the whole grid.

**Validation:** Same filter/scroll trace has fewer DOM elements, less scripting/layout/paint, and fewer duplicate network calls.

### Example 2: Forecast dashboard or trend chart

**Problem:** Changing a date/filter made the dashboard feel frozen.

**How to investigate:** Check Network for duplicate/large requests; record Performance to see whether the chart transformation or re-render blocks the main thread.

**Possible fixes:**

- Debounce rapid filter changes.
- Cancel an older request when a newer filter request starts.
- Ask the backend for already-aggregated chart data instead of sending raw records.
- Render the chart only after required data is ready.
- Lazy-load a heavy chart module when the dashboard route is opened.

**Validation:** The latest filter result appears sooner and the old request cannot overwrite it; the Performance trace has shorter main-thread work.

### Example 3: Initial load of a rarely used feature

**Problem:** A page loads a heavy feature that many users never open.

**Fix:** Code-split/lazy-load that route or component. Its JavaScript is downloaded when the user opens that feature, instead of increasing every user's initial bundle.

**Validation:** Network shows a smaller initial JS download; the feature chunk appears only when it is opened.

## 5. Interview-ready answer

Use this structure and replace brackets with your real details:

> “In the [feature], users experienced [specific delay]. I reproduced it with realistic data and recorded the action in Chrome DevTools with cache disabled and CPU throttling. Network showed [API/duplicate-request finding], and the Performance trace showed [JavaScript/layout/paint finding]. I changed [specific change]. Then I repeated the same trace and verified [observable result], while checking that [correctness behaviour] was unchanged.”

### Strong sample: Deals Grid

> “On a data-heavy Deals Grid, filtering and scrolling felt laggy. I first separated API time from browser time using Network and the Performance panel. The bottleneck was browser-side rendering work from too many rows and repeated updates, not just the API. I reduced the amount of data/DOM rendered at once and debounced filter input. I repeated the same filter and scroll trace to verify lower main-thread and rendering work, and checked that filter results and writeback behaviour stayed correct.”

Say **“I reduced the amount rendered”** if you did that. Say **“I introduced virtualization”** only if you genuinely implemented virtual scrolling.

### Strong sample: Dashboard filters

> “For a dashboard filter interaction, I used the Network waterfall to find repeated requests while users were changing filter values quickly. I debounced the input and ensured an older response could not replace the latest selection. I then compared the same interaction before and after, confirming fewer requests and a more responsive UI.”

## 6. Explain common fixes correctly

| Fix | What it really solves |
|---|---|
| Debounce | Prevents work/request on every keystroke |
| Pagination | Reduces data fetched and rendered at one time |
| Virtualization | Reduces DOM nodes by rendering visible rows only |
| Lazy loading | Reduces initial JavaScript for users who do not open a feature |
| Memoize/cache derived work | Avoids repeating the same expensive calculation |
| Cancel stale requests | Prevents wasted work and old data replacing new data |

## 7. Questions interviewers may ask next

**How did you know it was frontend, not backend?**  
Network showed the API duration; the Performance trace showed time spent after/around the response in JavaScript, layout, or paint.

**How did you measure improvement?**  
I repeated the same action under the same test conditions and compared request count/size, main-thread work, render work, and user-visible responsiveness. I report an exact number only when I recorded it.

**Why not optimize everything at once?**  
Because profiling identifies the biggest bottleneck. A focused change is safer and easier to validate.

**What would you monitor after release?**  
Frontend error monitoring, real-user performance metrics where available, API duration, and product feedback for the affected screen.

## Quick revision

```text
Network = requests, payloads, waterfall, duplicates
Performance = JavaScript, layout, paint, long main-thread work
Rendering = FPS and unwanted repainting

Answer = problem → evidence → root cause → fix → same-test validation
```

Further reading: [Chrome DevTools Performance panel](https://developer.chrome.com/docs/devtools/performance/overview) and [Rendering performance tools](https://developer.chrome.com/docs/devtools/rendering/performance).
