import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from satellite_scheduling.cli import main


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main(["--input-dir", "data/raw/", "--case-id", "0", "--output-dir", "results"])
    else:
        main()
