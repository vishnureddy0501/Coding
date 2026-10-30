# 07 — Design a Job Portal ★★★★★

Examples: LinkedIn Jobs, Naukri, Indeed. There are two main users:

- **Candidate:** searches jobs, uploads resume, applies, tracks application.
- **Company/recruiter:** creates jobs, sees applicants, and changes application status.

PostgreSQL is the source of truth. Search is optimised for finding jobs, not for deciding whether an application is valid.

## 1. Requirements

### Candidate side

- Sign up and create a profile.
- Upload one or more resumes.
- Search/filter/sort published jobs.
- Open job details, save a job, and apply once.
- See application status: submitted, reviewing, shortlisted, rejected, etc.

### Company/recruiter side

- Create a company and invite/manage recruiter members.
- Create a job as draft; publish, edit, close, or expire it.
- View applicants for only that company’s jobs.
- Review an applicant’s resume and update their application status.

### Important non-functional requirements

- Job search should feel fast, even with many jobs.
- A candidate must not apply twice to the same job.
- Closed/expired jobs must stop accepting applications.
- Recruiters must never see applicants belonging to another company.
- Resume files remain private.

## 2. Main data model

```text
users
├── id, email, name
└── created_at

companies
├── id, name, description, website
└── created_at

company_members
├── company_id, user_id, role             # owner | recruiter
└── created_at

candidate_profiles
├── user_id, headline, location, years_experience
└── skills_json                            # simple start; normalize later if needed

files
├── id, owner_id, storage_key, content_type, size_bytes
└── status                                 # uploading | processing | ready | failed

resumes
├── id, candidate_id, file_id, title, is_default
└── created_at

jobs
├── id, company_id, created_by_user_id
├── title, description, location, work_mode
├── employment_type, experience_min, experience_max
├── salary_min, salary_max, currency       # optional: show only if company provides it
├── status                                 # draft | published | closed | expired
└── published_at, expires_at, created_at, updated_at

applications
├── id, job_id, candidate_id, resume_id
├── status                                 # submitted | reviewing | shortlisted | rejected | withdrawn | hired
├── cover_note
└── applied_at, updated_at

application_status_history
├── id, application_id, from_status, to_status
├── changed_by_user_id, note, created_at

saved_jobs(candidate_id, job_id, created_at)

outbox_events
├── id, event_type, payload_json
└── status, created_at
```

Important database constraints:

```text
PRIMARY KEY(company_members.company_id, company_members.user_id)
UNIQUE(applications.job_id, applications.candidate_id)
UNIQUE(saved_jobs.candidate_id, saved_jobs.job_id)
```

### Why these tables?

- A company can have many recruiters, so use `company_members`; do not put one recruiter ID directly on `companies`. A user can be both a candidate and a recruiter.
- A resume is a business record; `files` only knows where the uploaded PDF lives.
- `applications` connects one candidate, one job, and the exact resume used at application time.
- Status history answers “who rejected/shortlisted this candidate and when?”

## 3. High-level design

```text
Candidate / Recruiter
        ↓
   API + Auth service
        ├── PostgreSQL  ← source of truth
        ├── S3          ← resume bytes (direct browser upload)
        └── Outbox / queue
              ├── Search index worker → OpenSearch
              └── Notification worker → email / in-app notification
```

Use one backend/API first. Split services only if the application truly grows.

## 4. Company/recruiter flow

### Create and publish a job

```text
1. Recruiter must be a company member with permission.
2. Recruiter creates job with status = draft.
3. Recruiter publishes it: status = published, published_at is set.
4. Same DB transaction writes job_published into outbox_events.
5. Worker reads outbox event and adds/updates document in OpenSearch.
```

Why draft first? A recruiter may need to save incomplete information before candidates can find it.

### Edit, close, and expiry

- Editing a published job updates PostgreSQL first, then asynchronously updates the search document.
- Closing a job changes it to `closed` and removes/marks it unavailable in search.
- A scheduled job changes `published` jobs past `expires_at` to `expired`.
- Job details API reads PostgreSQL and shows the latest truth even if search has a small delay.

### View applicants and update status

```text
Recruiter → GET /company/jobs/{jobId}/applications
        → API checks recruiter belongs to job.company_id
        → returns cursor-paginated applications

Recruiter → PATCH /applications/{id}
        → API verifies same company
        → updates status + inserts status-history row in one transaction
        → outbox event sends candidate notification
```

Do not let a recruiter send `companyId` from the UI and trust it. Derive the company from the job/application in the database.

## 5. Candidate flow

### Search and open jobs

```http
GET /jobs?q=python&location=hyderabad&workMode=remote&cursor=...
GET /jobs/{jobId}
```

- Search endpoint queries OpenSearch for keyword match, filters, facets, and relevance ranking.
- Job details endpoint can read PostgreSQL so a newly closed job is not accidentally shown as open.
- Use cursor pagination, not page number + large offset, for deep result lists.

### Upload a resume

```text
Candidate → API asks for presigned URL
Candidate → S3 uploads PDF directly
S3 event → worker validates/extracts text → files.status = ready
Candidate → API creates/chooses a resume record
```

Only allow a candidate to apply with a resume they own and whose file status is `ready`.

### Apply to a job

```text
1. Candidate selects a ready resume and clicks Apply.
2. API reads the job from PostgreSQL.
3. API verifies job is published and not expired.
4. API verifies resume belongs to candidate.
5. Insert application(status = submitted).
6. Write application_submitted event to outbox in the same transaction.
7. Notify company/recruiters asynchronously.
```

The unique `(job_id, candidate_id)` constraint is the final protection. If the candidate double-clicks Apply or two requests arrive together, only one insert succeeds; return “already applied” for the other request.

### Candidate tracks or withdraws

```http
GET    /me/applications?status=reviewing&cursor=...
PATCH  /applications/{id}/withdraw
GET    /me/saved-jobs?cursor=...
```

Candidate may view/withdraw only their own application. Usually withdrawal changes status to `withdrawn`; do not delete the record because it is useful audit history.

## 6. Search design

### Start simple

For a small job portal, PostgreSQL with indexes can support:

```text
status + published_at
location
company_id
employment_type / work_mode
```

### Add OpenSearch when search becomes important

OpenSearch is useful for:

- Full-text keyword matching in title/description.
- Typo tolerance: `pyhton` still finds `python`.
- Filters/facets: location, experience, work mode, employment type.
- Relevance scoring and large-scale search.

```text
Recruiter publishes/edits/closes job
        ↓ DB transaction
jobs table + outbox_event
        ↓ async worker
OpenSearch job document
```

Search is **eventually consistent**. It may take a few seconds for a new/edit/closed job to appear correctly in results. PostgreSQL remains the source of truth for applying.

## 7. Important correctness and security rules

| Problem | Correct handling |
| --- | --- |
| Candidate applies twice | Unique `(job_id, candidate_id)` constraint. |
| Job closes while candidate applies | In the apply transaction, re-check `status = published` and `expires_at`. |
| Recruiter accesses another company’s applicants | Authorize using `company_members` + job’s real `company_id`. |
| Candidate uses someone else’s resume ID | Check `resume.candidate_id = authenticated_user.id`. |
| Search still shows closed job | Details/apply query PostgreSQL and reject it; search worker catches up soon. |
| Notification/email fails | Keep application/job update committed; retry worker from queue. |
| Search indexing fails | Retry event; rebuild OpenSearch later from PostgreSQL jobs table. |
| Resume upload incomplete | Do not allow application until `files.status = ready`. |

## 8. Useful indexes

```text
jobs(status, published_at DESC)
jobs(company_id, status)
applications(job_id, applied_at DESC)
applications(candidate_id, updated_at DESC)
resumes(candidate_id, created_at DESC)
```

Add indexes only for queries you actually run. OpenSearch handles text search; PostgreSQL indexes handle ownership, status, and recruiter/candidate dashboards.

## 9. Scaling, later

- API servers stay stateless behind a load balancer.
- Browser uploads resumes directly to S3, not through API servers.
- Queue separates search indexing, email, and resume extraction from user requests.
- OpenSearch can scale separately from PostgreSQL.
- Use CDN/cache for company logos and public job-detail pages if traffic grows.
- Partition old applications/jobs only when data volume genuinely requires it.

## 10. Good interview answer

> I use PostgreSQL as the source of truth for companies, jobs, candidates, resumes, and applications. Recruiters create draft jobs and publish them; an outbox event updates OpenSearch asynchronously. Candidates search in OpenSearch but the apply API re-checks PostgreSQL, verifies resume ownership and job status, then inserts the application under a unique `(job_id, candidate_id)` constraint. Resumes are uploaded directly to S3 through presigned URLs. Recruiter status changes write history and trigger notifications asynchronously. Company membership checks ensure recruiters see only their own applicants.

## Quick check

**Why not treat OpenSearch as the job source of truth?**  
Its index can lag or be rebuilt. PostgreSQL performs the final publish/close/apply decisions.

**What prevents duplicate applications?**  
The database unique constraint, not only a disabled Apply button in the UI.

**Why store application status history?**  
It gives an audit trail and lets you answer who changed a decision and when.
