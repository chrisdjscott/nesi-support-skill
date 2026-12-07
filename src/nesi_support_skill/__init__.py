"""NeSI support skill package.

The package directory is a skill library: `SKILL.md` and `references/` are
force-included under `nesi-support/` at build time, so a host that scans a
library's immediate children finds the skill there.
"""

from importlib.resources import files


def skills_dir():
    """The skill library inside this installed package.

    Exposed via the `rse_agent.skills.nesi` entry point so a host agent
    discovers the skill without naming this package in its own code. The host
    coerces the returned `Traversable` to a `pathlib.Path`.
    """
    return files("nesi_support_skill")
