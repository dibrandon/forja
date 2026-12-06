"""FORJA launcher: works from any working directory without installing a package."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from forja.cli import main  # noqa: E402

sys.exit(main())
