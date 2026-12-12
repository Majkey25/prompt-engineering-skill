"""Terminal diagnostics shared by the prompt tools."""

import argparse
from typing import NoReturn


def escape_controls(text: str) -> str:
    """Keep printable paths intact, including Windows separators and quotes."""
    return "".join(char if char.isprintable() else repr(char)[1:-1] for char in text)


class PromptArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # argparse echoes unrecognized arguments verbatim.
        super().error(escape_controls(message))
