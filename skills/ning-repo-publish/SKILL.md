---
name: ning-repo-publish
description: >-
  Publish material from a private repository to a public GitHub repository safely:
  whitelist admission, de-identification at publish time, identity separation, and a
  pre-push final scan. 触发词：开源、公开发布、推到 GitHub、发布仓库、开源我的 skill、
  公开这个项目、脱敏、去掉个人信息再上传、白名单、推之前检查、commit 用哪个账号、
  push 显示的是别的账号、不小心推了不该推的、重写历史、force push、删库重建。
  Emits an admission decision, a de-identified public copy, and a pre-push report.
  Not for routine commits inside a private repo, creating or revising skills themselves
  (use ning-skill-forge), general git troubleshooting, or CI configuration debugging.
---

> Generated from SKILL.zh.md. Do not edit directly.

# ning-repo-publish

## 0 Hard rules

1. **Nothing is public by default.** Anything absent from the whitelist is not pushed. The safe default is a whitelist, never a blacklist.
2. **Pushing is irreversible.** Once git history is public, deleting the file does not remove it; once someone has cloned, even rewriting history cannot take it back. The pre-push check must therefore be confirmed by a human and can never be auto-skipped.
3. **Tooling does not travel with the artifact.** The publish script carries a sensitive-string blacklist, and that blacklist is itself made of sensitive information — it stays in the private repo.

## 1 Three modes

| Mode | What the user said | Go to |
|---|---|---|
| **First release** | "open-source this", "push it to GitHub" | §2 |
| **Incremental release** | "add one more skill up there", "update the public repo" | §3 |
| **Incident recovery** | "I pushed something I shouldn't have", "my email is in the commit" | §4 |

If you cannot tell, ask one question — only one.

## 2 First release

### 2.1 Admission: decide what may go public before anything else

**Walk the three criteria; one hit means it cannot be published** (details in `references/pre-push-checklist.md`):

```
1 Third-party copyrighted material?  audio, video, someone else's text, scraped data,
                                     third-party code with no LICENSE
2 Private paths or identity?         local absolute paths, cloud-drive folder names,
                                     real name, email, research field
3 Does it pass its own validator?    publishing something that fails your own standard
                                     discredits the whole repository
```

**Criterion 1 is the one most often underestimated**: a third-party repository with no LICENSE file reserves all rights by default and **may not be redistributed**. "Everyone shares it anyway" is not a licence.

### 2.2 Physical isolation: the public repo is its own directory, never a remote on the private one

```
private repo/     a remote here means a mis-push is possible, and it is irreversible
public repo/      separate directory, separate git, holds only whitelisted content
```

**Never run `git remote add` inside the private repo.** One slip of `git push` sends everything.

### 2.3 Whitelist plus publish script

Whitelist template in `templates/publish-whitelist.txt.tmpl`; `.gitignore` template in `templates/gitignore.tmpl`.

```bash
# Dry run first — prints the manifest, writes nothing
python skills/ning-repo-publish/scripts/01_01_01_白名单发布_260824.py

# Only after the manifest looks right
python skills/ning-repo-publish/scripts/01_01_01_白名单发布_260824.py --apply
```

The script does four things: run the validator, exclude run artefacts and media by rule, **substitute deterministically at publish time**, then scan for sensitive strings and refuse to write on any hit.

**De-identify through the pipeline, never by hand-editing the public copy.** Hand-editing creates two independently editable copies, which will drift. A single source plus a deterministic transform is the only reproducible arrangement.

**Known trap**: the substitution table cannot tell a real path that needs scrubbing from a counter-example being shown on purpose. Anywhere the docs demonstrate a *wrong* path, use placeholders (`<drive>:/<your path>/`), or the counter-example gets rewritten into the correct form and loses its meaning.

### 2.4 Identity: two independent dimensions

Details in `references/identity-and-history.md`.

```
Commit author (user.email)   -> who the Commits list shows, who gets the contribution
Push actor (credential/key)  -> who "X pushed" shows in Actions and Activity
```

**These are independent.** Fixing only the commit author still leaks the other account through the push event, and `--amend` cannot remove it.

Recommended setup for multi-account situations:

```bash
git config user.name  "<public identity>"        # repo-level; global stays untouched
git config user.email "<public identity email>"
git config core.sshCommand "ssh -i ~/.ssh/<dedicated key> -o IdentitiesOnly=yes"
git remote set-url origin git@github.com:<account>/<repo>.git
```

A dedicated SSH key binds to this one repository; existing HTTPS credentials and editor logins are unaffected.

**Commit trailers**: any `Co-Authored-By`-style attribution must be confirmed before going public. Adding it by default and noticing after the push leaves only history rewriting.

### 2.5 Pre-push final check (human confirmation, never skipped)

```
[ ] Full file manifest and total size, read line by line
[ ] Repository-wide sensitive-string scan, zero hits
[ ] Commit author field correct
[ ] No unintended trailer in the commit message
[ ] Repository visibility confirmed (Public / Private)
[ ] LICENSE and attribution correct
```

Print the manifest for the user and **wait for confirmation before pushing**.

### 2.6 Push

```bash
git remote add origin <url>
git push -u origin main
```

Then verify online: the author in the Commits list, the actor in Actions, README rendering, CI status.

## 3 Incremental release

1. Edit the source in the private repo (**only ever the private repo**; the public copy is an artefact)
2. Add a line to the whitelist when new content should go out
3. Re-run the publish script: dry run first, then `--apply`
4. Commit and push in the public repo

**The public repo never writes back.** One-way sync keeps the two from fighting.

## 4 Incident recovery

Triage by whether the pushed material has already been cloned:

```
Just pushed, no stars/forks/clones  -> recoverable; amend or delete-and-recreate
Already cloned or forked            -> not recoverable; the content is in other hands.
                                       Revoke any leaked credential or key and say so
                                       in the README
```

**Three tools, different reach** (details in `references/identity-and-history.md`):

| Tool | Can change | Cannot change |
|---|---|---|
| `git commit --amend --reset-author` | Author and message of the latest commit | Earlier commits, push events |
| `git push --force-with-lease` | Overwrite the remote branch | Actions runs and Activity events already recorded |
| **Delete and recreate the repo** | Everything, push events included | Copies already cloned by others |

**Prefer `--force-with-lease` over `--force`**: it refuses when the remote moved in the meantime instead of blindly overwriting.

**When a key or token leaks, the first step is always to revoke it**, not to delete the commit. Treat it as compromised even after deletion.

## 5 Seven checks before delivery

Reuse the seven standards in `ning-skill-forge/references/quality-bar.md`. This skill cares most about:

```
[ ] 1 Onboarding  Can someone clone and run it directly? Is the install command copy-pasteable?
[ ] 5 Cross-OS    Any hardcoded drive letters or platform-only commands in the public copy?
[ ] 6 README      Do the first three paragraphs answer what / how to install / what next?
```

## 6 What this skill does not do

- Routine commits inside a private repository (that is ordinary git work)
- Creating or revising skills themselves (use `ning-skill-forge`)
- **Never pushes on its own.** Pushing is an irreversible outward action and requires explicit human confirmation
- Delete any file automatically (AGENTS.md §5 hard constraint)
