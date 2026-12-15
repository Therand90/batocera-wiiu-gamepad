#!/usr/bin/python
"""Open the interactive installer locally, without SSH."""
import os
import shlex
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


sys.path.insert(0, str(ROOT/'payload'))
from ui import terminal_command


def command():
    return terminal_command(['/bin/bash', str(ROOT/'install-local-terminal.sh')], 'WiiU GamePad - Installation')


if __name__ == '__main__':
    cmd = command()
    print("Launching terminal:", cmd[0], flush=True)
    os.execv(cmd[0], cmd)
