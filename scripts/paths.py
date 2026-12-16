"""Where everything is. Change the environment variables, not this file.

  NEUROST_DIR  clone of NeurOST (https://github.com/smartin98/NeurOST), with its input_data/ set up as explained in
               its README (model weights, MUR SST, along-track SSH, patch grids).
               Default: a folder NeurOST/ next to this repository.
  DATA_DIR     data made by scripts/1_data and 2_reference, and analyses made by scripts/4_analysis. Default: data/
  RUNS_DIR     training results, weights and logs. Default: runs/
  FIGURES_DIR  figures. Default: figures/

Importing this module also makes NeurOST's code importable (`from src.interp_utils import ...`).
"""
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NEUROST = Path(os.environ.get("NEUROST_DIR", REPO.parent / "NeurOST")).expanduser().resolve()
DATA = Path(os.environ.get("DATA_DIR", REPO / "data")).expanduser().resolve()
RUNS = Path(os.environ.get("RUNS_DIR", REPO / "runs")).expanduser().resolve()
FIGURES = Path(os.environ.get("FIGURES_DIR", REPO / "figures")).expanduser().resolve()

if not (NEUROST / "src" / "interp_utils.py").exists():
    sys.exit(f"NeurOST not found in {NEUROST}: clone https://github.com/smartin98/NeurOST there, "
             "or set NEUROST_DIR to the folder of your clone.")
sys.path += [str(NEUROST), str(NEUROST / "src")]
