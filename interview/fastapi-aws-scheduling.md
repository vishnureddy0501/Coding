# Schedule Python Jobs with FastAPI and AWS

Use **Amazon EventBridge Scheduler** to decide *when* code runs, and **AWS Lambda** to run it.

Example: run an email job tomorrow or generate a report every morning.

## 1. Simple flow

```mermaid
flowchart LR
    U["User selects time"] --> F["FastAPI saves job"]
    F --> S["Create EventBridge schedule"]
    S -->|At the selected time| L["Lambda runs Python code"]
    L --> D[("Save result in database")]
```

**FastAPI creates the schedule. AWS remembers the time. Lambda executes the work.** FastAPI does not need to stay running until that time.

Scheduler does not directly call a Python function inside your FastAPI process. Put the job logic in a reusable Python module and deploy it with Lambda. Its handler reads the job ID and calls that logic.

## 2. Packages in FastAPI

```bash
pip install "fastapi[standard]" boto3
```

| Package | Why |
| --- | --- |
| `fastapi` | Accept the user's scheduling request. |
| `uvicorn` | Run the API; included by the standard installation. |
| `boto3` | Create/read/delete AWS schedules. |
| `pymongo`, optional | Store job state if using MongoDB. |

`json`, `datetime`, and `zoneinfo` are built into Python. No Celery or APScheduler is required for this Scheduler → Lambda flow.

## 3. AWS setup, once

1. Deploy a Lambda function containing the job code.
2. Create a Scheduler execution role that trusts `scheduler.amazonaws.com` and can invoke that Lambda.
3. Give FastAPI's AWS role permission to create schedules and pass that specific execution role (`iam:PassRole`).
4. Give Lambda its own permissions for logs, database access, and the job's other actions.

Use the application's AWS role/credential chain; do not hardcode AWS access keys. [AWS setup](https://docs.aws.amazon.com/lambda/latest/dg/with-eventbridge-scheduler.html)

## 4. Important scheduling syntax

| Expression | Meaning |
| --- | --- |
| `at(2026-12-01T09:00:00)` | Once, on December 1 at 9 AM in the configured timezone. |
| `rate(12 hours)` | Repeat at a 12-hour interval. |
| `cron(0 9 * * ? *)` | Every day at 9 AM in the configured timezone. |

AWS cron has six fields. Set `ScheduleExpressionTimezone="Asia/Kolkata"` for Indian local time. Timing has minute-level precision, not exact-second guarantees. [Schedule types](https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html)

Minimal SDK call, **not a complete API implementation**:

```python
import boto3, json

scheduler = boto3.client("scheduler", region_name="ap-south-1")
scheduler.create_schedule(
    Name="email-job-123",
    ClientToken="email-job-123-create-v1",
    ScheduleExpression="at(2026-12-01T09:00:00)",
    ScheduleExpressionTimezone="Asia/Kolkata",
    FlexibleTimeWindow={"Mode": "OFF"},
    ActionAfterCompletion="DELETE",  # Clean up this one-time schedule.
    Target={
        "Arn": lambda_arn,
        "RoleArn": scheduler_role_arn,
        "Input": json.dumps({"jobId": "job-123"}),
    },
)
```

`lambda_arn` identifies the deployed function; `scheduler_role_arn` identifies the role AWS uses to invoke it. Use trusted backend configuration for both. `ClientToken` makes retries of this identical schedule-creation request safe. [Boto3 reference](https://docs.aws.amazon.com/boto3/latest/reference/services/scheduler/client/create_schedule.html)

## 5. What should FastAPI save?

```text
jobId, jobType, scheduledTime, timezone, scheduleName, status, lastError
```

Flow: save `pending_schedule` → create AWS schedule → mark `scheduled` → Lambda runs → mark `completed` or `failed`.

If AWS creation fails, retain the pending record and retry. If its response is lost, use the same schedule name/token to reconcile. Return `202` with the job ID so the UI can check progress.

Useful APIs: `POST /jobs`, `GET /jobs/{id}`, and `POST /jobs/{id}/cancel`.

For cancellation, mark the database job canceled and call `scheduler.delete_schedule(Name=...)`. Lambda must check cancellation before starting; already-running work may be too late to cancel.

## 6. Failures and duplicates

- AWS may retry delivery. Lambda must check saved job state and use an atomic claim; duplicate invocations must not repeat completed work.
- For recurring jobs, identify each run by **job ID + scheduled occurrence time**, not job ID alone. Scheduler can inject `<aws.scheduler.scheduled-time>` into its input. [Context fields](https://docs.aws.amazon.com/scheduler/latest/UserGuide/managing-schedule-context-attributes.html)
- Configure Scheduler retry limits and an SQS dead-letter queue for failed target delivery. Lambda is invoked asynchronously: successful delivery does not mean your Python code succeeded. Configure Lambda's failure handling separately. [Scheduler failures](https://docs.aws.amazon.com/scheduler/latest/UserGuide/configuring-schedule-dlq.html)
- Check logs and job state. An uncertain external email send still needs reconciliation before resending.

For the standard Lambda setup, jobs must fit its 15-minute maximum timeout. For longer work, use Scheduler → SQS → a separately running worker/container. [Lambda timeout](https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html)

> Interview answer: “FastAPI saves the job and creates an EventBridge schedule using Boto3. At the chosen time, AWS invokes Lambda with the job ID. Lambda loads the job, checks its state, runs the Python logic, and saves the result.”
