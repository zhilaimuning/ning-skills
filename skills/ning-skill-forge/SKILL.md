---
name: ning-skill-forge
description: >-
  Create, adopt, or revise Agent Skills against a fixed house standard. Use when the
  user wants to build a new skill, turn a repeated workflow into a skill, internalize
  and adapt a third-party skill, fix a skill that never triggers or triggers wrongly,
  or change the rules of an existing skill. 触发词：做个 skill、写个 skill、建技能、
  创建 skill、把这套流程做成 skill、内化这个 skill、改造别人的 skill、调整 skill、
  skill 不触发、skill 乱触发、改 skill 的触发词、更新 skill、skill 规范、skill 结构。
  Always emits the mandatory trio: SKILL.md (English), SKILL.zh.md (Chinese source of
  truth), README.md (decisions and change history). Not for running the business task
  of an existing skill, writing ordinary scripts, or writing ordinary documentation.
---

> Generated from SKILL.zh.md. Do not edit directly.

# ning-skill-forge

## 0 Hard rules (three; violating any means rework)

1. **The trio is mandatory**: `SKILL.md` (English), `SKILL.zh.md` (Chinese source), `README.md` (decisions and change history).
2. **Frontmatter `name` must equal the directory name**, or the skill will never load.
3. **Chinese is the source, English is the artifact.** The `SKILL.md` body must open with `> Generated from SKILL.zh.md. Do not edit directly.`

## 1 Three modes (decide first)

| Mode | What the user said | Go to |
|---|---|---|
| **Create** | "make a skill that handles X", "turn this workflow into a skill" | §2 |
| **Adopt** | "this third-party skill is good but needs to fit my habits" | §3 |
| **Revise** | "this skill never fires", "this rule has to change" | §4 |

If you cannot tell, ask one question — only one.

## 2 Create

### 2.1 Root the need before writing any file

Ask exactly **one** question that turns a vague request into a decidable boundary:

> "When should this skill **not** fire?"

If that cannot be answered, the boundary is not thought through, and whatever gets written will be an omnipotent, useless skill. Counter-example: a skill named "data processing" can fire at any time, which means it should fire at no time.

Fix two things and record them in README:

- **What concrete problem it solves** (one falsifiable sentence)
- **What it emits** (a file? text? a single validation?)

### 2.2 Classify A / B / C — this decides how much skeleton to keep

```
A  Standard-type   Output has objective hard metrics (size, font size, dpi, field completeness)
                   e.g. ning-research-plot-standard, 信息卡设计
                   -> MUST have scripts/ validator + evals/
                      Hard metrics belong in assertions, not in model eyeballing

B  Workflow-type   Output is structured text; correctness is judged by a human
                   e.g. ning-session-digest, nature-reader
                   -> MUST have templates/ to freeze output structure + evals/
                      No validator script needed

C  Knowledge-type  Never executes on its own; only read by other skills
                   e.g. nature-shared
                   -> Only SKILL.md + SKILL.zh.md + README.md + references/
                      Cut everything else; do not create empty dirs for symmetry
```

**When unsure, classify lower.** Skeleton can be added later; empty directories from over-design never get filled.

### 2.3 Skeleton (use after trimming by type)

```
<skill-name>/
├── SKILL.md          required   English entry; "when to fire + main flow" only
├── SKILL.zh.md       required   Chinese source, the hand-edit entry
├── README.md         required   origin / decisions / rejected / changes / TODO
├── references/       common     heavy material, loaded on demand (A/B/C may all have it)
├── templates/        B required freezes output structure
├── scripts/          A required deterministic validation and execution
├── assets/           optional   samples, exemplars, portable prompts
└── evals/            A/B req.   regression cases
```

Loading is three-tiered, which dictates what goes where:

```
Tier 1  frontmatter (name + description)   always in context; costs tokens every session
Tier 2  SKILL.md body                      read only when trigger words match
Tier 3  other files in the directory       read only when explicitly referenced
```

Therefore: **the SKILL.md body carries routing only; heavy material sinks into references/**. README is never referenced by SKILL.md, so its runtime cost is zero.

### 2.4 Write the description (the highest-leverage step)

Details in `references/trigger-writing.md`. Three points:

- The description is the only part always in context. It decides whether the skill fires at all — far more important than the body.
- It must carry a `触发词：` Chinese trigger list **and** a `不用于：` exclusion list. No exclusions means misfires.
- Check trigger overlap against existing skills. Overlap means either merge them or state the division of labour explicitly.

### 2.5 Emit the trio

Order is fixed: `SKILL.zh.md` -> `SKILL.md` -> `README.md`. Templates live in `templates/`.

### 2.6 Self-check

```bash
python skills/ning-skill-forge/scripts/01_01_01_技能规范校验_260823.py skills/<skill-name>
```

Fix until it passes. Never deliver a skill that fails its own validator.

## 3 Adopt (internalize a third-party skill)

Details in `references/adopt-checklist.md`.

### 3.1 Read everything before touching anything

Read every file of the original skill first. Editing after reading only SKILL.md produces changes that fight the rules buried in `references/`.

### 3.2 Build the conflict table

Compare the original against `AGENTS.md` item by item. Conflicts must be fixed, never left:

| Check | House rule |
|---|---|
| Hardcoded `python` / `python3` interpreter | §6 — must be `python` |
| File naming vs `{大类}_{子类}_{序号}_中文说明_YYMMDD` | §4 |
| Plot sizing vs full 31x15 cm / half 15.5x15 cm | §9 |
| Any `plt.show()` or `bbox_inches='tight'` | §9 — both forbidden |
| Demands rounds of confirmation, or lists alternatives to pick from | §2 — violates the execution contract |
| Output language and reply format | §3 |

### 3.3 Record provenance (legal and traceability both require it)

README must state: original author / repository URL / commit or date adopted / licence / which parts were changed and why.

**Do not strip the original attribution.** Adapting is not appropriating.

### 3.4 Complete the trio

Third-party skills normally ship without `SKILL.zh.md` and without a README that meets this house standard. Add both.

## 4 Revise (change an existing skill)

### 4.1 Read README first

README carries a "rejected options" section. **Read it before editing** — many "new ideas" were tried and rejected months ago.

### 4.2 Triage by failure type

```
Should have fired, did not     -> edit the description trigger list; leave the body alone
Fired when it should not       -> add to the 不用于 exclusion list in the description
Fired correctly, output wrong  -> the problem is the body or references/; leave the description alone
Output right only sometimes    -> missing deterministic validation; add scripts/ per type A
```

**Wrong triage means no edit helps.** The most common error is editing trigger words when the output is what is wrong.

### 4.3 Append two records after every change

- Change record: date | what changed | why
- If any option was rejected along the way: the option, plus the reason for rejecting it

Changing files without appending records throws away the experience gained.

## 5 Seven checks before delivery

Running the validator only covers what can be asserted. Walk these seven; details and counter-examples in `references/quality-bar.md`.

```
[ ] 1 Onboarding    Can a stranger produce their first correct output in 5 minutes?
                    Does every failure path say what to do next?
[ ] 2 Token         description <= 1800 chars? Body <= 500 lines? Heavy material sunk?
[ ] 3 Programmatic  Is every if/else-able judgement in scripts/? Are exit codes right?
[ ] 4 Weak models   Any "reasonable / appropriate / as needed / depends"?
                    Can each be replaced by a concrete criterion?
[ ] 5 Cross-OS      Any hardcoded drive letters, backslash paths, platform-only commands?
[ ] 6 README        Do the first three paragraphs answer what / how to install / what next?
[ ] 7 Subjective    Type B: structural assertions split out? templates/ freezing structure?
                    Does evals/ carry negative cases?
```

The mechanisable parts of checks 2 and 5 are already in the validator; the other five must be walked by hand.

**Check 4 is the one most often missed**: skills get written using the strongest model, which guesses your intent correctly. A weaker model guesses wrong wherever intent was left implicit. Wherever "reasonable" or "as needed" appears, ask "exactly how much?" — being unable to answer means it was never decided.

## 6 After delivery

1. Run the validator; it must pass
2. Commit with a `skill(<skill-name>): ...` message prefix so `git log -- skills/<skill-name>/` stays searchable
3. Tell the user the new skill is usable in the current session — no restart needed

## 7 What this skill does not do

- Run the business task of another skill (that is that skill's job)
- Delete any file automatically (AGENTS.md §5 hard constraint)
- Edit `AGENTS.md` unless the user explicitly asks
