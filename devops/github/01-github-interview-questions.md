# Important Git and GitHub Interview Questions

## Basic questions

### 1. What is Git?

Git is a version-control system. It tracks code changes, maintain history of code. On commit, It creates new version. It is a local tool on your computer.

### 2. What is GitHub?

GitHub is an online platform that stores Git repositories, so you can share and collaborate with others.

### 4. What is a repository?

A project in Github.


### 7. What is the difference between `git clone`, `git pull`, and `git fetch`?

- `git clone`: downloads a repository for the first time.
- `git fetch`: we use git fetch for creating new branch from remote repository.
- `git pull`: downloads remote changes and merges them into the current branch.

### 8. What is the difference between `git add` and `git commit`?

- `git add`: stage the files.
- `git commit`: saves the selected changes in Git history.


## Collaboration questions

### 12. What is a code review?

A code review checks code quality, correctness, security, readability, and test coverage before merging.

### 13. What is the difference between a fork and a clone?

- **Fork:** creates a copy of a repository in your GitHub account.
- **Clone:** downloads a repository to your local machine.


### 16. What is the difference between merge and rebase?

- **Merge:** combines branches and preserves their history.
- **Rebase:** you are on feature-1 branch and you do git rebase master. then we get new commits from master and the new commits from feature-1 is replayed on top of master commits.

<img src="images/git-merge-vs-rebase.png" alt="Visual comparison of Git merge and rebase commit histories" width="900">


**Interview answer:**

> I mainly use merge because our team prefers preserving branch history. I understand rebase, but I avoid rebasing shared branches because it rewrites commit history.


## Common Git operations

### 19. What is `git stash`?

It temporarily saves uncommitted changes so you can switch branches and restore the changes later.

### 20. What is `git cherry-pick`?

It copies one specific commit from another branch into the current branch.

### 21. What is the difference between `git status`, `git diff`, and `git log`?

- `git status`: shows staged, unstaged, and untracked files.
- `git diff`: shows the actual code changes that are not staged.
- `git diff --staged`: shows the code changes added for the next commit.
- `git log`: shows the commit history.

### 22. What is `git show`?

`git show` displays the details and code changes of a specific commit.

```bash
git show <commit-id>
```

## GitHub workflow and security

### 24. What are GitHub Actions?

GitHub Actions automate tasks such as running tests, building an application, and deploying it when repository events occur.

### 25. What is CI/CD in GitHub?

- **CI:** automatically builds and tests every change.
- **CD:** automatically delivers or deploys approved changes.

### 26. How should secrets be handled in GitHub Actions?

Store them in GitHub Secrets and access them through the workflow. Never write secrets directly in code or workflow files.

### 27. What checks should run before merging a pull request?

- Build validation
- Unit and integration tests
- Linting and formatting
- Security checks
- Required code-review approvals


## Scenario-based questions

### 32. A secret was accidentally committed. Is deleting the file enough?

No. Immediately revoke or rotate the secret, remove it from Git history, and check where it may have been used.

## Practical interview questions

### 33. What is the difference between GitHub and GitLab?

We can self-host both Github, Gitlab both.
Both provide repositories, code reviews, DevOps, and CI/CD. There is no major difference for daily development; the choice usually depends on the company or team.

### 43. What are the common pull-request merge options?

- **Merge commit:** keeps all commits and adds a merge commit.
- **Rebase and merge:** adds the commits to the target branch in a straight line.

### 46. What is Git LFS?

Git LFS stores large files(video, audio, image etc) separately and keeps small references in Git.
