import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.gui import main as launch_gui


if __name__ == "__main__":
    raise SystemExit(launch_gui())