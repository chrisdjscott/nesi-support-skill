# AGENTS.md

Guidance for agents who maintain or extend this skill.

## What this repo is

A Claude Code / Agent SDK skill that teaches an agent how to use NeSI's Mahuika HPC cluster (operated by REANNZ since 2025). It is a **condensed, progressive-disclosure** rewrite of the public NeSI support docs, not a mirror.

- `SKILL.md` is the entry point. Loaded eagerly by the agent runtime.
- `references/` holds topic files loaded on demand when the user's question lands in that area.
- `support-docs/` is a git submodule pinned to <https://github.com/nesi/support-docs> (the upstream MkDocs site). Treat it as the **source of truth** when reconciling facts.

## Repository layout

```
.
├── SKILL.md                     # Eager-loaded entry point (keep small)
├── README.md                    # One-liner for humans browsing GitHub
├── LICENSE                      # GPLv3
├── AGENTS.md                    # This file
├── pyproject.toml               # Packaging metadata
├── .gitmodules                  # Pins support-docs submodule
├── .upstream-reconciled-sha     # SHA the derivatives last matched
├── scripts/
│   └── upstream_drift.py        # Drift report generator
├── references/
│   ├── sources.toml             # Canonical derivative-to-upstream mapping
│   ├── access-and-login.md
│   ├── containers.md
│   ├── debugging-efficiency.md
│   ├── filesystems.md
│   ├── hardware.md
│   ├── modules.md
│   ├── parallel-computing.md
│   ├── slurm.md
│   ├── slurm-examples.md
│   └── software/
│       ├── index.md             # Categorised table of all 53 per-app files
│       └── <package>.md         # One file per centrally-installed package
└── support-docs/                # Submodule, do not edit in place
    └── docs/
        ├── Getting_Started/
        ├── Batch_Computing/
        ├── Storage/
        ├── Software/
        │   ├── Available_Applications/   # Upstream per-package pages
        │   ├── Parallel_Computing/
        │   ├── Containers/
        │   └── Profiling_and_Debugging/
        ├── Data_Transfer/
        ├── Interactive_Computing/
        ├── Service_Subscriptions/
        ├── Policy/
        └── Tutorials/
```

## How the skill is meant to be used by the runtime

1. The runtime always sees `SKILL.md`. Its frontmatter `description` is what the model uses to decide whether to engage the skill, so wording there is load-bearing.
2. `SKILL.md` lists every reference file with a one-line "Load for" hint. The model reads only the files relevant to the current question.
3. For per-application questions, the model is told to load `references/software/index.md` first, then the specific `software/<package>.md`.

Keep this layered model intact. Do not collapse references back into `SKILL.md`, and do not bloat `SKILL.md` with content that belongs in a reference.

## Source-of-truth mapping

`references/sources.toml` is the canonical mapping of each derivative file to the upstream paths it draws from. The drift script (`scripts/upstream_drift.py`) reads it to flag derivatives needing review when the submodule advances.

Per-package files under `references/software/` are auto-matched against `support-docs/docs/Software/Available_Applications/` by lowercasing the stem and stripping underscores (e.g. `gromacs.md` matches `GROMACS.md`). Add an explicit entry in `sources.toml` only when the upstream filename diverges from that convention (e.g. upstream `TensorFlow_on_GPUs.md` for `tensorflow_gpu.md`).

Filenames in `references/software/` are lower-case ASCII (e.g. `gromacs.md`, `cp2k.md`, `tensorflow_gpu.md`). Upstream uses mixed case. When adding a new package, use the lower-case form and underscores for spaces.

## Style rules for content

These are non-negotiable. The agent that consumes this skill is token-sensitive.

- **British English** spelling (specialise, behaviour, optimise).
- **No em dashes**, no en dashes, no spaced hyphens used as sentence interrupters. Use periods, commas, or parentheses.
- **No flowery language**, no "I'd be happy to", no "Great question!". Direct and technical only.
- **No emojis**, no decorative Unicode, no callout boxes copied from MkDocs (`!!! note` etc.). Translate them to plain prose or drop them.
- **Terse over verbose**. The upstream docs target newcomers; this skill targets an agent that already knows Slurm exists. Drop introductory paragraphs, marketing, and screenshots.
- **No comments in code blocks** unless the comment carries information the surrounding prose does not.
- **Absolute paths** on Mahuika unless `~/` is meaningful.
- **Example project code is `nesi99991`** everywhere. Example username is `<username>`. Do not invent other placeholders.

## Frontmatter rules for `SKILL.md`

```yaml
---
name: nesi-support
description: <single paragraph, ~50-80 words>
---
```

- `name` is stable. Do not rename without coordinating with whoever ships this skill.
- `description` is what the runtime matches against user prompts. It must mention: Mahuika, REANNZ/NeSI, Slurm, modules, GPU, the filesystem names, Apptainer, and the kinds of questions that should trigger loading (submit job, run software, request GPU, troubleshoot). If you add a new domain (e.g. workflow managers, Globus, Jupyter), extend the description so the runtime can match.
- Keep `description` to one paragraph. The runtime truncates aggressively.

Reference files (`references/**/*.md`) do not need frontmatter.

## Adding a new per-application reference

1. Read the upstream page: `support-docs/docs/Software/Available_Applications/<Package>.md`.
2. Create `references/software/<package>.md` (lower-case, underscores for spaces).
3. Structure: one-line summary, module name(s), minimum-viable batch script, package-specific gotchas (GPU support, licence restrictions, scratch directory needs), links to upstream only if a long worked example would bloat the file.
4. Add the package to `references/software/index.md` in the correct category table. Categories currently are: chemistry/MD/quantum, bioinformatics/structural/genomics, climate/earth/engineering, ML/AI, programming languages, workflow/utilities. If a new category is needed, add a new table heading and a one-line description.
5. Cross-reference from `SKILL.md` is not required for individual packages, only the `index.md` is named there.

## Reconciling with upstream

`.upstream-reconciled-sha` at repo root records the most recent upstream commit the derivatives have been reconciled against. It is bumped by hand at the end of each reconcile pass.

The workflow when upstream changes:

1. Bump the submodule:
   ```
   git submodule update --remote support-docs
   ```
2. Generate a drift report:
   ```
   uv run scripts/upstream_drift.py > /tmp/drift.md
   ```
   The report groups changed upstream files by derivative, with inline diffs in `<details>` blocks. Pass `--no-diff` for just the checklist, or `--since <sha>` to compare against a different SHA.
3. Walk the report. For each derivative, decide: ignore (no material change), small edit, or rewrite from the upstream page. Preserve the layered structure (orientation in `SKILL.md`, detail in `references/`). Do not move detail upward. Most changes are version bumps, partition renames, quota tweaks, or new GPU types. **When rewriting a file, preserve any `LOCAL-NOTE` blocks** (see "Local notes and corrections"); re-insert them if a full rewrite would drop them.
4. Update `references/sources.toml` if new upstream files are now relevant or existing mappings have shifted.
5. Bump `.upstream-reconciled-sha` to the new submodule HEAD:
   ```
   git -C support-docs rev-parse HEAD > .upstream-reconciled-sha
   ```
6. Commit the submodule pin, the SHA file, the mapping, and updated derivatives together.

After editing any reference, re-read `SKILL.md` to check its one-line "Load for" hint for that file is still accurate.

Never commit changes made **inside** `support-docs/`. That tree is upstream-only.

## Local notes and corrections

Sometimes the skill needs a fact that upstream states obliquely, scatters across pages, or omits entirely, often to pre-empt a known wrong assumption (for example, agents wrongly believing compute nodes need an HTTP proxy for internet access). Mark such deliberately-authored content so a later reconcile pass does not silently drop it when rewriting the file from upstream.

Wrap the block in HTML-comment markers:

```markdown
<!-- LOCAL-NOTE start: <short-slug> | agent-authored clarification, preserve across reconciles (see AGENTS.md "Local notes and corrections") -->
... content ...
<!-- LOCAL-NOTE end -->
```

Rules:

- **Preserve** `LOCAL-NOTE` blocks across reconciles. If you rewrite the surrounding file from an upstream page, carry the block over.
- **Ground it in upstream where possible.** If an upstream page supports the fact, add that page to the derivative's `references/sources.toml` mapping (with a comment naming the note), so the drift script flags the block for review when the source changes. The outbound-internet note in `access-and-login.md` is mapped this way to `Getting_Started/FAQs/Mahuika_HPC3_Differences.md`.
- **Update, do not blindly keep.** A `LOCAL-NOTE` is preserved, not frozen. If upstream later contradicts it, correct the note (and, if the note is now redundant with the main text, remove it).
- Keep blocks small and self-contained. One fact per block. Follow all the style rules above (no em dashes, British English, terse).

Current `LOCAL-NOTE` blocks:

- `references/access-and-login.md` (`outbound-internet`): login and compute nodes have direct outbound internet, no proxy required; outbound IP range for licence-server allowlisting.
- `references/hardware.md` (`a100-40gb-node-count`): 3 A100 40 GB nodes per `sinfo` and `slurm-limits.json`, where upstream `Hardware.md` says 2. Remove once upstream agrees.
- `references/hardware.md` (`genoa-single-socket-nodes`): 4 single-socket 84-core genoa nodes (`l13` to `l16`) present in `sinfo` and `slurm-limits.json` but missing from upstream `Hardware.md`.

## Things that drift and need watching

- **Operator name**: NeSI is now operated by REANNZ (transition in 2025). Older upstream pages may still say "NeSI" as the operator. The skill currently writes "NeSI's Mahuika HPC cluster (operated by REANNZ)". Keep that phrasing.
- **Login host**: `mahuika` via the `lander` jump host. Older docs reference `mahuika01`, `mahuika02`, or `ssh nesi`. Newer docs use `ssh mahuika`. Both still work for many users.
- **Partitions**: `milan`, `genoa`, and `hugemem` currently. `hugemem` (Intel Cascade Lake, 1.5-6 TB) must be requested explicitly. The older `large`, `bigmem`, and genoa A100 40 GB setups are gone. Do not reintroduce them.
- **GPU types**: A100 SXM4 80 GB (milan, 4 per node, NVLink), A100 PCIe 40 GB (milan, 3 per node, no NVLink), RTX PRO 6000 (96 GB), H100 NVL (94 GB), L4 (24 GB). Slurm type strings are lower-case (`a100`, `pro_6000`, `h100`, `l4`); `a100` matches both A100 types, select with `--constraint=a100_80gb` or `a100_40gb`. P100, A40, and the genoa A100 40 GB were retired.
- **Filesystem quotas**: `/home` 20 GB, `/nesi/project` 100 GB soft / 110 GB hard, `/nesi/nobackup` 2 TB, `nobackup` auto-cleans files untouched for 90 days. Cross-check with `Storage/Filesystems_and_Quotas.md` before changing.
- **Slurm limits**: upstream `Job_Limits.md`, `Debug_QoS.md` and `Job_Prioritisation.md` render numbers from `support-docs/docs/assets/slurm-limits.json` via `support-docs/macro_hooks.py` (CPU counts there are hardware threads; the docs halve them). Read the JSON, not the Markdown templates, when checking limits. Debug QoS is currently 15 min, 1 job, 2 nodes, 168 cores, 512 GB, 2 GPUs.
- **AI agent rules**: upstream `Software/AI_Agents/` and `Announcements/AI_Agent_Rules.md` are deliberately not mapped. Agent rules change how every consuming agent behaves, so they will be added separately after testing against a real agent. Do not add a derivative for them during a routine reconcile.
- **Toolchains**: `foss-2023a`, `intel-2022a`, etc. Newer toolchains appear yearly. Update `references/modules.md` when EasyBuild rolls one out.
- **Example project code**: always `nesi99991`. Do not use real project codes.

## What not to add

- Account-management, billing, allocation-request, or governance workflows. Those belong in the upstream docs and route to `support@nesi.org.nz` or `my.nesi.org.nz`. The skill should say "ask NeSI support" rather than mirror policy text.
- Screenshots, GIFs, or any binary assets. The skill is text-only.
- Anything specific to one user's project, dataset, or pipeline.
- MkDocs-specific markup (`!!! tip`, `=== "Tab"`, snippet includes). Translate to plain Markdown.
- Tutorials. The skill is reference, not pedagogy. If a tutorial is essential, link to the upstream page instead of inlining.

## Sanity checks before committing

- `SKILL.md` is still under ~100 lines.
- Every file under `references/` is referenced from either `SKILL.md` or `references/software/index.md`.
- `references/software/index.md` lists every file in `references/software/` (except itself).
- Every file in `references/software/` is either auto-matched or has an explicit entry in `references/sources.toml`. Verify with `uv run scripts/upstream_drift.py --no-diff` (no warnings on stderr).
- No em dashes anywhere (`grep -nP "—|–| - " references/ SKILL.md`).
- No US spellings introduced (`grep -nE "specialize|behavior|optimize|color\b|center\b" references/ SKILL.md` and review).
- Example project code is `nesi99991`, not a real code.

## When in doubt

The upstream is authoritative. If `support-docs/` and a `references/*.md` disagree, the upstream wins and the reference needs updating. If the upstream is silent and you cannot verify a fact, write "check `module spider <name>`" or "see <https://docs.nesi.org.nz/>" rather than guess.
