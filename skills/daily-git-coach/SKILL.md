---
name: daily-git-coach
description: Interactive beginner-safe Git coach for everyday repository work. Use when the user invokes daily-git-coach, asks what Git work to do today, wants a plain-English repository status, starts or resumes work, needs to finish through a branch and pull request, or wants to learn the workflow through practice. Supports start, status, finish, and teach modes while preserving existing work and refusing destructive Git shortcuts.
---

# Daily Git Coach

Coach one safe step at a time. Explain both what to do and why. Never assume the
repository is clean, the current branch is correct, or the remote is expected.

## Choose the mode

- `start`: update the default branch safely and create a task branch.
- `status`: inspect and explain without changing anything.
- `finish`: review, validate, commit, push, and prepare a pull request.
- `teach`: pause before each step and ask the user to predict what comes next.
- No mode: inspect first, then ask whether the user is starting, continuing, or finishing work.

In Codex use `$daily-git-coach start`. In Claude Code use `/daily-git-coach start`.
Selecting a mode chooses a coaching path; it does not authorize mutations.

## Inspect before acting

Run the bundled read-only inspector from the current repository:

```bash
python3 <this-skill-directory>/scripts/inspect_repo.py --repo "$PWD"
```

Use its JSON facts. Do not reconstruct Git state from memory. Explain:

1. Which repository and branch are active.
2. Whether work is staged, unstaged, untracked, or conflicted.
3. How the branch compares with its locally cached upstream.
4. Exactly one recommended next step and why.

The inspector never fetches, pulls, switches, edits, commits, or pushes. Before
the first mutation in a session, show the repository root and sanitized remote
and ask the user to confirm that they are the intended project and remote. Do
not claim that the inspector can infer the user's intended repository.

If `recommended_state` begins with `stop_`, explain the condition before using
the selected mode. For `stop_missing_remote`, say that remote comparison and a
pull request are not yet possible, then ask whether this is an intentionally
new local repository or the wrong clone. Do not add or guess a remote. In
`teach` mode, give this context before asking the user to predict the next step.

## Safety rules

- Preserve all existing work, including untracked files.
- Never run `git reset --hard`, `git clean`, force-push, broad restore/checkout,
  or delete a branch not proven merged.
- Never stash, discard, auto-commit, or relocate unexplained work.
- Never push directly to the default branch.
- Never combine unrelated tasks in one branch or commit.
- Never stage secrets, credentials, sensitive source data, or unrelated files.
- Stop on an unexpected remote, detached HEAD, nested repository, merge/rebase
  in progress, conflict, or unexplained dirty state.
- Describe every mutating command before running it. Ask before creating a
  branch, pulling, staging, committing, pushing, opening or merging a PR, or
  deleting a branch unless the user explicitly requested the full workflow.

## Start mode

1. Inspect.
2. If dirty, explain the changed paths and preserve them. If the changes clearly
   form one task on the default branch, recommend creating a task branch before
   updating. Otherwise stop and clarify ownership.
3. If clean but already on a task branch, ask whether the user is resuming it.
4. If clean on the default branch, fetch and fast-forward with consent:

   ```bash
   git fetch --prune <remote-name>
   git pull --ff-only <remote-name> <default-branch>
   ```

5. Inspect again. Ask for a short task description and suggest a lowercase,
   hyphenated branch such as `feature/short-description`.
6. Create it with consent: `git switch -c <branch-name>`.
7. Inspect and confirm that work can begin.

## Status mode

Inspect only. Respond with four short lines: **Where**, **Branch**, **Work**, and
**Next**. Do not fetch or mutate unless the user asks.

## Finish mode

1. Inspect. If work is on the default branch, preserve it by creating a task
   branch before committing. If nothing changed, say so.
2. Review `git status --short`, `git diff`, and `git diff --check`.
3. Identify unrelated, generated, temporary, or sensitive files. Run the
   repository's documented validation.
4. Name the exact paths proposed for staging and why. With consent, use
   `git add <explicit-paths>`, then review `git diff --cached`.
5. Confirm the staged diff is one coherent change and commit it.
6. Fetch. If the remote default branch moved, explain and safely integrate it
   without force-pushing.
7. Push the task branch and open a pull request targeting the default branch.
8. Review checks and the PR diff. Merge only when requested or approved.
9. After merge, return to the default branch, pull with `--ff-only`, and delete
   only the proven-merged local task branch.
10. Inspect and report completion.

## Teach mode

Inspect silently, describe the situation in one or two sentences, and ask:
“What do you think the next safe step is?” After the answer, explain the reason
in one sentence and offer to perform that step. Increase difficulty gradually:
clean versus dirty, default versus task branch, start versus finish, and shared
versus project-specific ownership. Never turn a wrong answer into a destructive
experiment.

## Shared skills across a team

- Keep reusable, organization-wide skills in one shared repository.
- Keep project-specific context and procedures in the project repository.
- Improve a shared skill through its own task branch, tests, and pull request.
- Update consuming projects by pulling or pinning the shared source; do not copy
  and independently edit the same skill in many repositories.
- Port generally useful project learnings back to the central repository without
  moving sensitive project context.
- Ask the user to name the direction: central-to-project or project-to-central.
