"""CLI integration placeholder.

The first MVP intentionally does not execute arbitrary CLI commands.
Before implementing SSH/CLI, confirm the supported access method,
authentication, command syntax, privilege model, and prompt behavior
for the target AudioCodes SBC version.
"""


class AudioCodesCLIClient:
    def __init__(self) -> None:
        raise NotImplementedError(
            "CLI execution is not enabled in this read-only REST MVP. "
            "We will implement it after validating the device's SSH/CLI workflow."
        )
