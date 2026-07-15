# Daily Git Coach

An open-source, beginner-safe Git coach for **Codex** and **Claude Code**. It
looks at your real repository, explains what is happening in plain English, and
walks you through one safe next step at a time.

It helps you:

- begin the day from the latest shared version;
- work in a task branch instead of directly on the default branch;
- finish through a focused commit and pull request;
- avoid overwriting, deleting, or mixing up existing work;
- practice until the workflow becomes a habit; and
- share central AI skills with coworkers without making drifting copies.

The bundled inspector is read-only. It never fetches, pulls, switches branches,
edits files, commits, or pushes.

## Install

You need Git, Python 3.10 or newer, and Codex or Claude Code.

```bash
git clone https://github.com/multiplai-ai/daily-git-coach.git ~/.local/share/daily-git-coach
bash ~/.local/share/daily-git-coach/install.sh --both
```

Install only one version with `--codex` or `--claude` instead of `--both`.
The installer creates links to one canonical copy; it will not overwrite an
existing skill with the same name.

## Use it

From inside the repository you want to work on:

| Goal | Codex | Claude Code |
|---|---|---|
| Start safely | `$daily-git-coach start` | `/daily-git-coach start` |
| Explain status | `$daily-git-coach status` | `/daily-git-coach status` |
| Finish and open a PR | `$daily-git-coach finish` | `/daily-git-coach finish` |
| Learn through practice | `$daily-git-coach teach` | `/daily-git-coach teach` |

The coach inspects first, explains the result, and asks before Git steps that
change anything unless you explicitly asked it to complete the full workflow.

## Update

```bash
git -C ~/.local/share/daily-git-coach pull --ff-only
```

Because both assistants point to this clone, one update keeps both in sync.

## Share central skills with coworkers

Use the same pattern for a team skill library:

1. Put reusable skills in one central Git repository.
2. Give each coworker one local clone and link their assistant to it.
3. Keep project-specific facts and sensitive context in project systems, not in
   the central skill.
4. Improve shared skills on a task branch and merge through review.
5. Teammates pull the approved version instead of copying folders between
   projects.

This creates one source of truth while still letting every project use the same
procedures.

## No-install prompt

If you cannot install a skill, paste this into Codex or Claude Code:

> Act as my beginner-safe Git coach. Before suggesting changes, inspect the
> current repository, branch, remote, default branch, working-tree changes,
> conflicts, operations in progress, and cached upstream relationship. Explain
> the state in plain English and recommend exactly one safe next step with its
> reason. Preserve all existing work. Never use reset --hard, git clean,
> force-push, broad restore/checkout, or direct pushes to the default branch.
> Never stage secrets, sensitive data, temporary files, or unrelated changes.
> Ask before branch creation, pulling, staging, committing, pushing, opening or
> merging a pull request, or deleting a proven-merged branch. When I say start,
> safely update the default branch and create a task branch. When I say finish,
> review and validate the diff, stage explicit paths, commit one coherent
> change, push the task branch, and prepare a pull request. When I say teach,
> ask me to predict each next step before explaining it.

## Uninstall

```bash
bash ~/.local/share/daily-git-coach/uninstall.sh
rm -rf ~/.local/share/daily-git-coach
```

The uninstall script removes only links that point to this clone. Review the
`rm -rf` path before running it.

## License

[MIT](LICENSE)
