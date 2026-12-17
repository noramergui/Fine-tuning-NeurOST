"""Where everything is. Change the environment variables, not this file.

  NEUROST_DIR  clone of NeurOST (https://github.com/smartin98/NeurOST), with its input_data/ set up as explained in
               its README (model weights, MUR SST, along-track SSH, patch grids).
               Default: a folder NeurOST/ next to this repository.
  DATA_DIR     data made by scripts/1_data and 2_reference, and analyses made by scripts/4_analysis. Default: data/
  RUNS_DIR     training results, weights and logs. Default: runs/
  FIGURES_DIR  figures. Default: figures/
  SWOT_DIR     folder of the SWOT L3 files (sub-folders included). The .csv files of DATA_DIR (column `fichier`) keep
               the absolute path of the SWOT files on the machine that made them; with SWOT_DIR set, the files are
               looked for by name in this folder instead. Default: not set, the paths of the .csv are used as they are.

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
SWOT = Path(os.environ["SWOT_DIR"]).expanduser().resolve() if os.environ.get("SWOT_DIR") else None
_swot_index = None


def swot_file(path):
    """Where to read a SWOT file listed in a .csv: the path as it is, or, if SWOT_DIR is set, the file of the same name
    in SWOT_DIR (or in one of its sub-folders)."""
    global _swot_index
    if SWOT is None:
        return str(path)
    name = Path(path).name
    if (SWOT / name).exists():
        return str(SWOT / name)
    if _swot_index is None:
        _swot_index = {f.name: f for f in SWOT.rglob("SWOT_L3_LR_SSH_Expert_*.nc")}
    if name not in _swot_index:
        raise FileNotFoundError(f"{name} not found in SWOT_DIR = {SWOT}")
    return str(_swot_index[name])


if not (NEUROST / "src" / "interp_utils.py").exists():
    sys.exit(f"NeurOST not found in {NEUROST}: clone https://github.com/smartin98/NeurOST there, "
             "or set NEUROST_DIR to the folder of your clone.")
sys.path += [str(NEUROST), str(NEUROST / "src")]
