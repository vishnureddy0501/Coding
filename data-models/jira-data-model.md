# Jira Data Model

This interview design models a Jira-style work tracker in PostgreSQL. A project owns work items, usually called issues in APIs and schemas. Each issue stores its current state, while workflows define the allowed changes and an audit log records what happened.

## 1. Entity relationships

```mermaid
erDiagram
    WORKSPACE ||--o{ PROJECT : contains
    PROJECT ||--o{ ISSUE : owns
    ISSUE_TYPE ||--o{ ISSUE : classifies
    ISSUE o|--o{ ISSUE : parents
    WORKFLOW ||--o{ WORKFLOW_TRANSITION : defines
    STATUS ||--o{ ISSUE : describes
    ISSUE ||--o{ ISSUE_LINK : source
    ISSUE ||--o{ ISSUE_LINK : target
    ISSUE ||--o{ ISSUE_COMMENT : receives
    ISSUE ||--o{ ISSUE_CHANGE : records
    BOARD ||--o{ SPRINT : originates
    SPRINT ||--o{ SPRINT_ISSUE : includes
    ISSUE ||--o{ SPRINT_ISSUE : participates
```

## 2. Projects and issues

`PK` means primary key. `FK` means foreign key. The schemas show representative fields.

| Table | Core fields | What it stores |
|---|---|---|
| `workspaces` | `id` (PK), `name` | Tenant boundary for project data and configuration. |
| `users` | `id` (PK), `display_name` | A person who can report, own, review, or comment on an issue. |
| `workspace_members` | `workspace_id` (FK), `user_id` (FK), `role` | Workspace membership and workspace-level access. |
| `projects` | `id` (PK), `workspace_id` (FK), `key`, `name`, `lead_user_id` (FK) | Project identity and ownership. Project keys are unique within a workspace. |
| `issue_types` | `id` (PK), `workspace_id` (FK), `name`, `hierarchy_level` | Types such as epic, story, task, bug, and subtask. |
| `issues` | `id` (PK), `project_id` (FK), `number`, `type_id` (FK), `parent_issue_id` (nullable FK), `summary`, `description`, `status_id` (FK), `priority`, `reporter_id` (FK), `assignee_id` (nullable FK), `resolution`, `created_at`, `updated_at`, `version` | The current record for one piece of work. |

Use an immutable `issues.id` for foreign keys and derive the display key, such as `PAY-42`, from the project key and issue number. Allocate numbers atomically per project and enforce `UNIQUE (project_id, number)`. When a project rename or issue move changes a display key, a key-history table can resolve old links to the same issue ID.

`parent_issue_id` models hierarchy. For example, epic `PAY-10` can contain story `PAY-42`, which can contain subtask `PAY-43`. Validate allowed type pairs and reject cycles when changing the parent. Jira's standard hierarchy includes epics, standard work items, and subtasks. [Atlassian work types](https://support.atlassian.com/jira-cloud-administration/docs/what-are-issue-types/)

`issue_links(source_issue_id, target_issue_id, link_type_id, created_by, created_at)` models relationships such as blocks, duplicates, and relates to. Each type defines the labels to show in both directions. A `blocks` edge from `PAY-41` to `PAY-42` appears as `is blocked by` on `PAY-42`. This many-to-many relationship can coexist with the parent hierarchy. [Atlassian issue links](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-links/)

## 3. Workflows and change history

| Table | Core fields | What it stores |
|---|---|---|
| `statuses` | `id`, `workspace_id`, `name`, `category` | Reusable workflow states grouped under To Do, In Progress, or Done. |
| `workflows` | `id`, `workspace_id`, `name`, `initial_status_id` | A state machine and the initial status for new issues. |
| `workflow_statuses` | `workflow_id`, `status_id` | Statuses available within a workflow. |
| `workflow_transitions` | `id`, `workflow_id`, `from_status_id`, `to_status_id`, `name` | The actions that move an issue between states. |
| `project_type_workflows` | `project_id`, `type_id`, `workflow_id` | The workflow to use for each issue type in a project. |
| `issue_changes` | `id`, `issue_id`, `actor_id`, `created_at` | The audit record for one update. |
| `issue_change_items` | `change_id`, `field_key`, `old_value`, `new_value` | Field-level changes grouped under the same update. |

A bug might follow `Open → In Progress → Ready for QA → Done`, with a reopen transition from `Done` to `Open`. The transition can require a resolution before closing the issue. An issue's status describes its current position in the workflow. Its resolution captures the outcome, such as `Fixed` or `Duplicate`. [Atlassian workflow transitions](https://support.atlassian.com/jira-cloud-administration/docs/create-workflow-transitions/)

When a user changes an issue from `Open` to `In Progress`, check permissions and the permitted transition. In the same transaction, update the issue row and append a change record with the old and new status. Use a row lock or compare the expected `version` so a concurrent edit cannot silently overwrite the update. This preserves a fast current-state read and a chronological history. [Atlassian issue changelogs](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/)

## 4. Boards, sprints, and releases

| Table | Core fields | What it stores |
|---|---|---|
| `boards` | `id`, `workspace_id`, `name`, `type`, `filter_id` | A Scrum or Kanban view backed by a saved issue filter. A filter can span projects. |
| `board_columns` | `id`, `board_id`, `name`, `position` | The display order of columns on a board. |
| `board_column_statuses` | `board_column_id`, `status_id` | The statuses a column displays. Several statuses can share a column. |
| `sprints` | `id`, `origin_board_id`, `name`, `state`, `goal`, `start_at`, `end_at`, `completed_at` | A planning interval created from a Scrum board. |
| `sprint_issues` | `sprint_id`, `issue_id`, `added_at`, `removed_at` | Issue participation in sprints, including completed sprints. |
| `versions` | `id`, `project_id`, `name`, `release_date`, `released` | Project release versions. |
| `issue_versions` | `issue_id`, `version_id`, `kind` | The versions an issue affects or is planned to fix. |

An issue can appear on several boards when it matches their filters. The same issue can also have a history across several sprints. For example, if `PAY-42` carries over from Sprint 8 to Sprint 9, preserve its Sprint 8 association for reporting and add a Sprint 9 association. Keep the change log for cases where the issue is added to or removed from the same sprint repeatedly. [Atlassian Jira Software API](https://developer.atlassian.com/cloud/jira/software/rest/intro/)

## 5. Collaboration, custom fields, and permissions

| Table | Core fields | What it stores |
|---|---|---|
| `issue_comments` | `id`, `issue_id`, `author_id`, `body`, `created_at`, `updated_at` | Discussion, paginated per issue. |
| `issue_attachments` | `id`, `issue_id`, `uploader_id`, `storage_key`, `filename`, `content_type`, `size_bytes` | Attachment metadata. File contents live in object storage. |
| `issue_watchers` | `issue_id`, `user_id` | Users who subscribe to updates for an issue. |
| `issue_labels` | `issue_id`, `label` | Searchable tags attached to an issue. |
| `custom_fields` | `id`, `workspace_id`, `name`, `data_type` | Field definitions such as Story Points or Customer Impact. |
| `custom_field_contexts` | `id`, `field_id` plus project and issue-type mappings | Where the field is available and which defaults or options apply. |
| `issue_field_values` | `issue_id`, `field_id`, `value` | Per-issue values validated against the applicable context and data type. |

Keep frequently filtered system fields, such as status and assignee, as columns on `issues`. Flexible fields can use a separate value table with JSONB values to support scalars and multi-select options. Use typed storage or indexes for custom fields that need heavy range filtering or sorting. [Atlassian custom field contexts](https://support.atlassian.com/jira-cloud-administration/docs/view-a-field-context-and-how-its-set-up/)

Model project roles and action permissions separately from workspace membership. Add issue-level visibility rules when a project has restricted work items. Apply the same visibility checks to search results, board counts, comments, attachments, and linked-issue details. [Atlassian issue link permissions](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-links/)

## 6. Indexes and query patterns

| Index or constraint | Query or rule |
|---|---|
| `projects(workspace_id, key)` unique | Resolve a project by its display key. |
| `issues(project_id, number)` unique | Resolve `PAY-42` and enforce project-local numbering. |
| `issues(project_id, status_id, updated_at DESC)` | List a project's issues by status and recent activity. |
| `issues(assignee_id, updated_at DESC)` | List work assigned to a user. Apply workspace and project visibility separately. |
| `issues(parent_issue_id)` | Load an epic's children or a story's subtasks. |
| `issue_links(source_issue_id, link_type_id, target_issue_id)` unique, plus an index on `target_issue_id` | Look up links from either endpoint and prevent duplicate directed links. |
| `sprint_issues(sprint_id, issue_id)` unique, plus an index on `issue_id` | Load sprint scope and an issue's sprint history. |
| `issue_comments(issue_id, created_at, id)` | Paginate issue discussion in stable order. |
| `issue_changes(issue_id, created_at, id)` | Read issue history in stable order. |

PostgreSQL owns the transactional records. A saved filter can compile into parameterized queries for common board views. As text search or custom-field filtering grows, a search index can serve those reads. An outbox can publish committed issue changes to the index and notification workers. Search results can lag behind the issue detail view, and each read path must enforce visibility.
