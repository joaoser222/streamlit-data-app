---
name: git-commit
description: >
  RESTRICTED USE: activate ONLY when the user types exactly "commit" (the
  single lowercase word). DO NOT activate for "commitar", "comitar", "make a
  commit", "git commit", "git push", "push", "ship it", "done" or any other
  variation. When activated, it analyzes the changed files with git diff,
  groups them into logical commits following the Angular Convention with
  Portuguese descriptions, shows the proposed commits ending with "Aguardando
  confirmação de commit", and only stages, commits and pushes after the user
  confirms. Never commits or pushes directly to `master`: changes go on a
  branch created from `master`, and `master` only receives merges of those
  branches.
compatibility:
  - git
  - conventional-commits
  - angular-convention
---

# Commit Skill

## When to use

Activate this skill **exclusively** when the user types the exact word
**`commit`** in the chat. Any other wording does not activate it.

## Prerequisites

- Git configured with `user.name` and `user.email`.
- Remote `origin` configured with push permissions.
- The existing history predates the Angular Convention (it uses sentence-style messages); do not
  rewrite it. The convention applies to new commits only.

## Hard rules

- **Never commit or push directly to `master`.** If the current branch is
  `master`, create a branch from it first (`feature/<slug>`, `bugfix/<slug>`
  or `chore/<slug>`) and commit there.
- **`master` only receives merges** of those branches. Never write commits to
  `master` by any other path.
- **Branch names are always fully in English** (`chore/rename-data-sources-to-sources`).
  Only commit descriptions are in Portuguese.
- **Show the plan before running any write command.** No `git add`,
  `git commit`, `git merge` or `git push` until the user confirms.
- Communicate with the user and write commit descriptions in **Portuguese
  (pt-BR)**.

## Branch flow

1. Start from an up-to-date `master`: `git checkout master && git pull origin master`.
2. Create the work branch from it: `git checkout -b <prefix>/<slug>`.
3. Commit on that branch only.
4. Push the branch, then merge it into `master` (Step 6).

## Commit format

```
<type>(<scope>): <description in Portuguese>
```

### Types

| Type | When to use |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `refactor` | Code refactoring with no behavior change |
| `chore` | Infrastructure, CLI, config, build tasks |
| `docs` | Documentation |
| `test` | Tests |
| `style` | Code formatting, linting |


Use the most specific scope possible. If changes span several contexts, use
the main context or split them into separate commits.

### Description

- **Always in Portuguese (pt-BR).**
- Start with a verb in the present indicative: "adiciona", "corrige",
  "remove", "atualiza", "refatora", "cria", "implementa". Not "adicionado".
- At most **72 characters**.
- Lowercase first letter. No trailing period.

Use the app module as scope: `core`, `sources`, `pipelines`, `metrics`,
`views`, `deps`, `config`.

## Execution flow

### Step 1: Prepare the branch and analyze changes

If the current branch is `master`, create a work branch from it **before**
any commit. Uncommitted changes carry over to the new branch:

```bash
git checkout master
git pull origin master
git checkout -b <prefix>/<slug>
```

Then run `git status --short` and `git diff --name-status HEAD` to list the
modified, added, deleted and untracked files. Files already covered by
`.gitignore` must never be committed.

For renames, git shows `D` and `A` until the old and new paths are staged
together. Stage both in the same commit so git records the rename.

### Step 2: Group into logical commits

1. **Same module and same type** → one commit.
2. **Same module and different types** → separate commits (for example one
   `feat` and one `fix` become two commits).
3. **Different modules** → one commit per module.
4. **Very small related changes** (one or two trivial files of the same
   feature) → may share one commit.
5. **Config, database and infrastructure** → `chore(config)`,
   `chore(db)`, `chore(deps)`, and so on.

The goal is cohesive, atomic commits.

### Step 3: Show the proposed commits

Present the list in this format (the layout and the closing line stay in
Portuguese, because they are shown to the user):

```
========================================
  Branch: feature/<slug> (created from master)
  Proposed commits:
========================================

1/2: feat(pipelines): corrige etapas do pipeline
  Files:
    M pipelines/clients.py
    M pipelines/sales.py

2/2: chore(config): atualiza o gitignore
  Files:
    M .gitignore

========================================
  Aguardando confirmação de commit
========================================
```

End the message with the exact sentence **"Aguardando confirmação de commit"**.

### Step 4: Wait for confirmation

Run no write command in this step. If the user confirms ("ok" only), go to Step 5. If the user rejects
or asks for changes ("adjust" only), adjust the plan and show it again.

### Step 5: Apply the commits

For each proposed commit, in the order shown:

1. Stage exactly the listed files:
   ```bash
   git add <file1> <file2> ...
   ```
2. Create the commit:
   ```bash
   git commit -m "<type>(<scope>): <description>"
   ```
   When a body is needed to justify the change:
   ```bash
   git commit -m "<type>(<scope>): <description>" -m "<body>"
   ```

Push the work branch only **after all commits are created**:

```bash
git push -u origin "$(git branch --show-current)"
```

### Step 6: Merge the branch into master

Only after the branch push succeeds, merge it into `master`:

```bash
git checkout master
git pull origin master
git merge --no-ff <branch>
git push origin master
```

Never merge a branch that was not created from `master`.

### Step 7: Report the result

After a successful merge, report in Portuguese:

```
Commits enviados e branch <branch> mesclada em master!
```

If any step fails, show the error and stop. Do not retry with `--force` or
`--no-verify`.

## Examples

### Example 1: One module

Changed files:
```
M pipelines/clients.py
M pipelines/sales.py
M pipelines/__init__.py
```

Generated commit:
```
feat(pipelines): adiciona novas etapas de validação de dados
```

### Example 2: Many Modules

Changed files:
```
M pipelines/clients.py
M views/client_sales.py
```

Generated commits:
```
1/2: feat(pipelines): atualiza o carregamento de dados
2/2: feat(views): corrige exibição do nome de clientes no dashboard
```

### Example 3: Fix and chore in the same batch

Changed files:
```
M .env.example
M requirements.txt
```

Generated commits:
```
1/2: fix(config): atualiza variáveis de exemplo padrão
2/2: chore(deps): atualiza as dependências do projeto
```

## Red flags
- Committing or pushing directly to `master`.
- Merging a branch that was not created from `master`.
- Committing `.env`, databases, caches or anything listed in `.gitignore`.
- Descriptions longer than 72 characters, or written in English.
- Pushing before every commit of the batch is created.
