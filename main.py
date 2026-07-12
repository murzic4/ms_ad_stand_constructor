#!/usr/bin/env python3
"""Active Directory / Samba Stand Constructor

Graphical application for designing AD/Samba stand configurations.
Supports drag-and-drop, YAML import/export, undo/redo, and context validation.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import App


def main():
    app = App()
    app.run()


if __name__ == "__main__":
    main()
