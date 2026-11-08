# HR Portal — Simple System Design

An internal website where **HR manages employee information** and **employees manage their own requests and documents**.

Assume one company and users already logged in. Keep payroll calculation, recruitment, and performance reviews outside this first version.

## 1. Who can do what?

| Feature | HR side | Employee side |
| --- | --- | --- |
| Employee profiles | Add employees; update department, manager, role, and employment status. | View own profile; edit allowed personal details. |
| Leave | Configure leave types/balances; handle authorized approvals. | Check balance, request leave, and view status. |
| Attendance | Review records and correct mistakes with a reason. | Check in/out and view own attendance. |
| Documents | Upload policies, letters, and payslips for permitted employees. | Download own documents and shared policies. |
| Announcements | Publish company updates. | Read updates. |
| Reports | View authorized headcount, attendance, and leave summaries. | View own records. |

A **manager** is also an employee, with permission to approve assigned team requests. Salary/payslip access needs an explicit permission; being a manager does not automatically grant it.

## 2. Quality requirements

- Employees must not access another employee's private records.
- Approvals and leave balances must stay consistent.
- Repeated clicks must not create duplicate requests or deductions.
- Lists/reports must be paginated and responsive.
- Record important HR changes: who changed what, when, and why.

## 3. High-level architecture

```mermaid
flowchart TB
    E["Employee / Manager UI"] --> API["FastAPI backend"]
    H["HR UI"] --> API
    API --> ACCESS["Permission checks"]
    ACCESS --> DB[("PostgreSQL")]
    API -->|Authorize file access| FILES[("Private document storage")]
    DB -->|Saved background work| W["Background workers"]
    W --> N["Notifications / report generation"]
```

| Component | Why |
| --- | --- |
| Frontend | Separate employee and HR pages using shared components. |
| FastAPI | Validate requests, check permissions, and apply business rules. |
| PostgreSQL | Store related records and save approval/balance changes together. |
| Private file storage | Keep PDF/document bytes outside normal database queries. |
| Workers | Handle notifications and large reports without blocking requests. |

Start with one backend application with separate modules. Microservices are not needed for every feature.

## 4. Main tables

| Table | Important fields / purpose |
| --- | --- |
| `employees` | ID, name, work email, department, manager ID, status. |
| `user_permissions` | User ID, role/permission: controls allowed actions. |
| `leave_balances` | Employee ID, leave type, year, entitlement, used days. |
| `leave_requests` | ID, employee ID, dates, calculated days, approver ID, status, request key. |
| `attendance` | Employee ID, work date, check-in/out times. |
| `documents` | ID, employee ID when private, type, storage key, visibility. |
| `announcements` | ID, title, body, published time. |
| `audit_logs` | Actor, action, affected record, time, reason. |
| `outbox` | Saved notification/report work waiting for a worker. |

Unique rules: work email; employee/type/year balance; request key per employee; one attendance record per employee/workday in this simple single-shift version.

Store event times in UTC and display them in the company timezone. Leave dates/workdays follow the configured company calendar.

## 5. APIs

| API | Used by / purpose |
| --- | --- |
| `GET /me`, `PATCH /me` | Employee: read/edit allowed personal fields. |
| `POST /employees` | HR: create an employee. |
| `GET /employees?cursor=...`, `PATCH /employees/{id}` | HR: list employees and change authorized work details. |
| `GET /me/leave-balance` | Employee: remaining leave. |
| `POST /leave-requests`, `GET /me/leave-requests` | Employee: request leave and see progress. |
| `GET /approvals` | Manager/HR: requests they may approve. |
| `POST /leave-requests/{id}/decision` | Assigned approver: approve/reject. |
| `POST /leave-requests/{id}/cancel` | Employee: cancel under company policy. |
| `POST /attendance/check-in`, `POST /attendance/check-out` | Employee: record attendance. |
| `GET /me/attendance` | Employee: own attendance history. |
| `GET /documents`, `GET /documents/{id}/download` | Return only permitted files; authorize every download. |
| `POST /documents`, `POST /announcements` | Authorized HR users: upload/publish. |
| `GET /announcements`, `POST /reports` | Read updates or request an authorized report. |

The backend derives employee identity from the current user. Hiding HR buttons in the UI is not an access-control mechanism.

## 6. Low-level flow: leave approval

```mermaid
sequenceDiagram
    participant E as Employee
    participant A as FastAPI
    participant D as Database
    participant M as Manager

    E->>A: Request leave with unique request key
    A->>A: Validate dates and calculate working days
    A->>D: Save pending request and notification work
    A-->>E: Pending approval
    M->>A: Approve request
    A->>D: Begin transaction and lock request plus balance
    A->>A: Check approver, pending status, balance and overlap
    A->>D: Mark approved, deduct balance, save audit and outbox
    D-->>A: Commit
    A-->>M: Approved
    Note over A,E: Worker delivers notification after commit
```

**Why one transaction?** We cannot show approved leave without deducting its balance, or deduct twice when two approval requests arrive together.

- Remaining balance = entitlement − used days. Pending requests do not deduct in this design; approval rechecks availability.
- Count working days, excluding configured weekends/holidays. Reject invalid or conflicting dates.
- If the request is already decided, do not apply the deduction again.
- Rejection does not deduct. Canceling approved leave restores it once, if policy allows.

## 7. Other important flows

```text
HR adds employee → validate email/permissions → save → employee record available

Employee checks in → identify employee + workday → save once → show attendance

Employee downloads payslip → check ownership/permission → short-lived file URL

HR requests report → save job → worker creates file → authorized download
```

Deactivate departing employees rather than deleting their history. Remove access immediately and keep past attendance/approvals according to company retention policy.

## 8. Scaling and failures

- Add FastAPI instances behind a load balancer; keep saved state in shared storage.
- Index employee/date and approver/status queries. Paginate tables; generate large reports in workers.
- Keep document storage private; scan uploads and limit file size/type.
- Save outbox work with the business change. Notification failure must not undo an approved request.
- Retry background jobs safely. Database failure means no successful approval response.
- Audit balance corrections, attendance corrections, role changes, and private-document access without logging document contents.

> Interview answer: “The portal has HR and employee views backed by the same permission-checked APIs. PostgreSQL stores employee records, attendance, and leave. Leave approval and balance deduction happen together. Private files stay in document storage, while workers handle notifications and reports.”
