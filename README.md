# nesi-support-skill

Agent skill for running workloads on NeSI's Mahuika HPC cluster (operated by REANNZ). Condensed from the public [nesi/support-docs](https://github.com/nesi/support-docs).

Covers SSH access, Slurm job submission, the Lmod module system, filesystems (`/home`, `/nesi/project`, `/nesi/nobackup`), GPU usage, MPI/OpenMP, Apptainer containers, debugging job efficiency, and per-application guides for 53 supported scientific packages.

## What gets shipped

Only two paths are part of the skill itself:

- `SKILL.md`
- `references/`

Everything else (`support-docs/`, `AGENTS.md`, this README) is for maintenance and is not loaded by the agent.

## Install

Drop `SKILL.md` and `references/` into the skills directory your agent reads from. Common locations:

| Agent / runtime | Target |
| --- | --- |
| Claude Code, project scope | `.claude/skills/nesi-support/` |
| Claude Code, user scope | `~/.claude/skills/nesi-support/` |
| Supported by many agents, project scope | `.agents/skills/nesi-support/` |

Pick one and copy:

```bash
git clone https://github.com/chrisdjscott/nesi-support-skill.git
mkdir -p ~/.claude/skills/nesi-support
cp -r nesi-support-skill/SKILL.md nesi-support-skill/references ~/.claude/skills/nesi-support/
```

Or symlink during development so edits in the repo show up immediately:

```bash
ln -s "$PWD/nesi-support-skill/SKILL.md"   ~/.claude/skills/nesi-support/SKILL.md
ln -s "$PWD/nesi-support-skill/references" ~/.claude/skills/nesi-support/references
```

The directory name under `skills/` is arbitrary, but `nesi-support` matches the `name:` in `SKILL.md` frontmatter and is the easiest to recognise later.

## Updating from upstream

The `support-docs/` git submodule is the source of truth.

```bash
git submodule update --init --recursive          # first time
git submodule update --remote support-docs       # pull latest upstream
uv run scripts/upstream_drift.py > /tmp/drift.md # what needs reconciling
```

`scripts/upstream_drift.py` diffs the submodule from the SHA in `.upstream-reconciled-sha` to current HEAD and groups changed upstream files by derivative. The mapping lives in `references/sources.toml`. See `AGENTS.md` for the full reconcile workflow.

## Triggering

The skill activates when a user asks an agent about Mahuika, NeSI, Slurm jobs, modules, GPUs on the cluster, or any of the 53 indexed scientific packages. See the `description:` field in `SKILL.md` for the exact match surface.

## Disclaimer

This skill is an independent project and is not officially affiliated with, endorsed by, or maintained by NeSI or REANNZ. For authoritative documentation, see <https://docs.nesi.org.nz/>. For account or support issues, contact `support@nesi.org.nz`.

## Licence

GPLv3. See [LICENSE](LICENSE).

This work is a condensed, modified derivative of [nesi/support-docs](https://github.com/nesi/support-docs), first packaged 2026.

- Upstream content copyright © REANNZ / NeSI, distributed under GPLv3.
- Modifications copyright © 2026 The University of Auckland.
