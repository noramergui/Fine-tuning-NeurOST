# Fine-tuning NeurOST on SWOT: from the nadir track to the KaRIn swath

Can a deep-learning SSH mapping model predict the 2D swath of SWOT (KaRIn) from its 1D nadir track, together with
gridded SSH and SST? This repository fine-tunes [NeurOST](https://github.com/smartin98/NeurOST) (Martin et al., 2024)
on real SWOT data (July 2023 – July 2025), in two regions: the Gulf Stream and the Azores.

Every script explains at its top what it does, how to run it and what it writes (`python <script> --help`).

## The five experiments

The model gets the inputs below and is trained to predict the KaRIn SSH of the pass. Each experiment is trained in
both regions with 3 seeds, on 30 randomly drawn NeurOST patches per region, and is tested on a fixed evaluation patch,
on periods never seen in training.

| Experiment (name in the code) | What the network gets | 
| --- | --- | 
| `one_nadir_ssh` | the nadir track of the pass | 
| `one_nadir_ssh_sst` | the nadir track of the pass + 30 days of MUR SST | 
| `two_nadirs_ssh` | the SWOT nadir + Sentinel-6 tracks of 30 days | 
| `two_nadirs_ssh_sst` | the same + 30 days of SST | 
| `anomalies` | nadir − reference; it predicts KaRIn − reference | 

The reference map of part 2 is the operational NeurOST SSH + SST map built with SWOT nadir and Sentinel-6 only (all
other altimeters left out), the situation of a long climate record made with two reference altimeters.

## Requirements

1. **NeurOST.** Clone https://github.com/smartin98/NeurOST and set it up as explained in its README, with the data
   listed in [Data to download with NeurOST](#data-to-download-with-neurost) below. Our scripts use its code (`src/`),
   its weights and, for the reference maps, its `predict_ssh.py` and `merge_maps.py`. They look for it in a folder
   `NeurOST/` next to this repository, 
   for example : 
   ```
   projects/
    ├── NeurOST/                     ← git clone https://github.com/smartin98/NeurOST
    │   └── input_data/              ← downloaded data with downloaders.py
    └── neurost-swot-finetuning/     ← this repository
    ```

2. **Python environment.** The NeurOST environment (`environment.yml` of NeurOST, PyTorch with a GPU), plus `h5py`,
   `pandas`, `pyarrow`, `scipy`, `xarray` and `matplotlib`.

3. **SWOT data.** SWOT L3 `SWOT_L3_LR_SSH_Expert` v3.0 (AVISO), July 2023 – July 2025, in one folder.

### Data to download with NeurOST

Everything goes to NeurOST's `input_data/`, run from the root of the NeurOST clone.

| What | How | Used by |
| --- | --- | --- |
| Model weights `model_weights/simvp_ssh_ns1000000_global_weights_epoch45` (SSH) and `simvp_ssh_sst_ns1000000global_weights_epoch46` (SSH + SST) | `./setup.sh` | every training starts from them; reference maps |
| Auxiliary files (`auxilliary/`: land mask, MDT, distance to coast) and global patch grid `coord_grids.npy` | `./setup.sh` | reference maps; regional grids below |
| MUR L4 SST, coarsened (`mur_coarse_zarrs/`, one zarr per day), 11/07/2023 → 13/07/2025 | `python src/downloaders.py 2023-07-11 2025-07-13 <n_workers>` | `regrid_sst.py`, `build_two_nadir_inputs.py`, reference maps |
| CMEMS L3 along-track SSH (`cmems_sla/`): only SWOT nadir (`swon`) and Sentinel-6 LR (`s6a-lr`) are used | the same command, then see below | `build_two_nadir_inputs.py`, reference maps |
| Regional patch grids `coord_grids_gulfstream.npy` (44 patches) and `coord_grids_azores.npy` (45 patches) | see below | reference maps, random patches, Gulf Stream evaluation patch (n° 23) |

**Along-track SSH: use delayed time.** All other altimeters are left out of our inputs (`--withheld_sats al alg c2n
h2b j3n s3a s3b s6a-hr`), so only two folders matter. We used:

| Folder | Files | Period |
| --- | --- | --- |
| `cmems_sla/swon/` | delayed time (`dt_global_swon_phy_l3_1hz_*`) | 21/07/2023 → 19/11/2024 |
| `cmems_sla/swon/` | near real time (`nrt_global_swon_phy_l3_1hz_*`) | 20/11/2024 → 31/07/2025 |
| `cmems_sla/s6a-lr/` | delayed time (`dt_global_s6a_lr_phy_l3_1hz_*`) | 01/07/2023 → 31/07/2025 |

`src/downloaders.py` alone does not give this: after 14/06/2024 it only downloads near-real-time files, which have no
`s6a-lr` (the reference maps would then have no Sentinel-6 after that date), and whose `swon` files before 20/11/2024
are an older version (vT22024) that differs from the SWOT L3 v3.0 nadir by about 2.4 cm (up to 70 cm). Download the
`dt_` files of `swon` (until 19/11/2024) and `s6a-lr` (whole period) from the CMEMS product
`SEALEVEL_GLO_PHY_L3_MY_008_062`, the one `downloaders.py` uses before 14/06/2024, and remove the `nrt_` `swon` files
before 20/11/2024. Delete NeurOST's `input_data/sla_cache/` after any change in `cmems_sla/`: it caches the
along-track data per period.

**Regional patch grids.** They are the patches of the global `coord_grids.npy` whose centre is in a lon/lat box, in
the same order (the order gives the number of the Gulf Stream evaluation patch):

```
python -c "
import numpy as np
G = np.load('input_data/coord_grids.npy'); lon, lat = G[:, 64, 64, 0], G[:, 64, 64, 1]
for name, (w, e, s, n) in {'gulfstream': (-68.9, -51, 30.5, 44.5), 'azores': (-37, -20, 26, 40)}.items():
    np.save(f'input_data/coord_grids_{name}.npy', G[(lon >= w) & (lon <= e) & (lat >= s) & (lat <= n)])
"
```

**Not from NeurOST:** SWOT L3 KaRIn (requirement 3), downloaded from AVISO.

### Folders and environment variables

Where things are written can be changed with environment variables (see `scripts/paths.py`):

| Variable | Content | Default |
| --- | --- | --- |
| `NEUROST_DIR` | clone of NeurOST | `../NeurOST` |
| `DATA_DIR` | examples, patch grids, SST and reference on the patches, analyses | `data/` |
| `RUNS_DIR` | training results, weights, logs | `runs/` |
| `FIGURES_DIR` | figures | `figures/` |

None of these folders is versioned. All commands below are run from the root of this repository.

## Using the prepared data package

Instead of downloading and computing everything, you can start from our data package
`donnees_finetuning_neurost_swot/` (about 200 GB), available on request from the author. Once you have it, put each
folder where the scripts expect it:

| Folder | Size | Where to put it | Content |
| --- | --- | --- | --- |
| `neurost_input_data/` | 32 GB | `$NEUROST_DIR/input_data/` | weights of the two NeurOST models, auxiliary files, patch grids (global, Gulf Stream, Azores), coarsened MUR SST (11/07/2023 → 13/07/2025), along-track SSH of SWOT nadir (`cmems_sla/swon`) and Sentinel-6 LR (`cmems_sla/s6a-lr`), already in the delayed-time / near-real-time mix described above |
| `reference_maps/` | 82 GB | `$NEUROST_DIR/predictions/merged_products/` | reference maps (SWOT nadir + Sentinel-6, SSH + SST) on the test periods, one per day |
| `data/` | 43 GB | `data/` of this repository (or `DATA_DIR`) | outputs of steps 1 and 2: patches, passes, nadir → KaRIn examples, SST and reference on the patches, 2-nadir inputs; `analyses/` holds the outputs of step 4 |
| `runs/` | 0.4 GB | `runs/` of this repository (or `RUNS_DIR`) | results and weights of the trainings (5 experiments × 2 regions × 3 seeds) |
| `swot_l3_v3/` | 42 GB | anywhere (see the SWOT paths below) | the 3,271 SWOT L3 `SWOT_L3_LR_SSH_Expert` v3.0 files that cross our patches |

You can also leave `data/` and `runs/` where they are and point to them:
`export DATA_DIR=<destination>/data RUNS_DIR=<destination>/runs`.

What you need depends on what you want to redo:

- **Only the figures** (step 5): `data/` and `runs/`. Then run the scripts of step 5 directly.
- **Train and analyse** (steps 3 to 5): `neurost_input_data/` (at least the weights), `data/`, `reference_maps/` and
  `swot_l3_v3/` (for the spectra).
- **Everything from the start** (steps 1 to 5): `neurost_input_data/` and `swot_l3_v3/`; `data/`, `runs/` and
  `reference_maps/` are then recomputed.

Things to know:

- **SWOT paths.** The `.csv` files of `data/` (column `fichier`) keep the absolute path of the SWOT files on the
  original server, `/data1/data/obs/level3/SWOT/V-3/`, and `compute_spectra.py` reads the files from it. The simplest
  is to make this path point to your copy: `ln -s <destination>/swot_l3_v3 /data1/data/obs/level3/SWOT/V-3`.
  Otherwise, replace this path in the `.csv` files and run step 4 again.
- **NeurOST cache.** After copying `cmems_sla/`, start with an empty `$NEUROST_DIR/input_data/sla_cache/`: NeurOST
  reuses an existing cache without looking at `cmems_sla/`.
- The other altimeters are not included: they are all left out of the inputs.

## Step 1: make the data (`scripts/1_data/`)

Once per region, in this order.

| Order | Script | What it does |
| --- | --- | --- |
| 1 | `draw_random_patches.py` | draws the centres of the 30 training patches at random (at sea, covered by the reference maps) |
| 1b | `make_patches.py` | makes one patch at a given centre (evaluation patch) |
| 2 | `list_swot_passes.py` | finds the SWOT passes that cross the patches (about 20 min) |
| 3 | `build_examples.py` | makes the nadir → KaRIn pairs and splits them into train / val / test by date; `--overlap` for the random patches |
| 4 | `regrid_sst.py` | puts the MUR SST on the grid of the patches (models with SST) |
| 5 | `build_two_nadir_inputs.py` | makes the 2-nadir × 30-day inputs (`two_nadirs_*` experiments) |
| — | `swot_dataset.py` | gives the examples to the network in the NeurOST format; imported, not run |

Example for the Azores:

```
python scripts/1_data/draw_random_patches.py data/coord_grids_Azo_aleatoire.npy --coverage $NEUROST_DIR/input_data/coord_grids_azores.npy --map <any reference map .nc> --box -43 -14 22 44
python scripts/1_data/list_swot_passes.py <SWOT folder> data/coord_grids_Azo_aleatoire.npy data/passages_Azo_aleatoire.csv
python scripts/1_data/build_examples.py data/coord_grids_Azo_aleatoire.npy data/passages_Azo_aleatoire.csv data/exemples_Azo_aleatoire --overlap
python scripts/1_data/regrid_sst.py data/sst_Azo_aleatoire data/coord_grids_Azo_aleatoire.npy
python -u scripts/1_data/build_two_nadir_inputs.py azores
```

The evaluation patch is made the same way, with `make_patches.py ... --centre -28.5 33` and without `--overlap`
(Gulf Stream: patch 23 of NeurOST's `input_data/coord_grids_gulfstream.npy`). Our evaluation sets only keep the passes
with at least 75 nadir cells: add a column `garde = n_nadir >= 75` to their `.csv` (`swot_dataset.py` uses it).

The names and columns of the data files are in French, as in our original data (`exemples_*` = examples, `passages_*`
= passes, `fichier` = file, `feuille` = patch number, `jeu` = set: train / val / test / gap, `garde` = kept,
`entrees` / `cibles` = inputs / targets, `aleatoire` = random). The names of the files expected by the training are in
`REGIONS`, at the top of `scripts/3_training/common.py`.

## Step 2: compute the reference maps (`scripts/2_reference/`)

| Script | What it does |
| --- | --- |
| `run_reference_test.sh` | reference NeurOST maps (SWOT nadir + Sentinel-6, SSH + SST) on the test periods, Gulf Stream and Azores |
| `run_reference_trainval.sh <region>` | the same maps on the training and validation periods; only the values we need are kept (disk space) |
| `extract_reference.py` | reads the reference at the points of the examples; called by `run_reference_trainval.sh` |

They take several hours: run them in the background (`nohup setsid bash scripts/2_reference/run_reference_test.sh > /dev/null 2>&1 &`).

## Step 3: train (`scripts/3_training/`)

```
python -u scripts/3_training/train.py <experiment> <region> --seed <0, 1 or 2>
```

`<region>` is `gulf_stream` or `azores`. `--check` evaluates the original NeurOST and stops before training: do it
before any long run. The settings (3000 steps, learning rate 3e-5, batch 4, validation every 100 steps, frozen
BatchNorm, 3 seeds), the regions and the experiments are at the top of `common.py`; to add a region, complete
`REGIONS`. Results go to `runs/<experiment>/<region>_seed<seed>.json` (curves and scores) and `.pt` (weights of the
best validation step).

## Step 4: analyse (`scripts/4_analysis/`)

In this order, after the trainings:

| Script | What it computes |
| --- | --- |
| `evaluate_test_passes.py all` | predictions of the test passes (96 in the Gulf Stream, 92 in the Azores) for every experiment |
| `error_statistics.py all` | RMSE per period and per distance to the nadir, gain of the fine-tuning, improved passes |
| `compute_spectra.py <region>` | segments along the swath for the spectra (functions in `spectra.py`) |
| `step0_loss.py` | training loss before fine-tuning (step 0 of the curves) |
| `error_vs_track_days.py` | error of the original NeurOST against the number of days of nadir tracks it gets |
| `anomaly_train_loss_fixed.py` | loss of the anomaly experiment on a fixed subset of training examples |

## Step 5: figures (`scripts/5_figures/`)

The scripts per experiment take the name of an experiment, or `all`.

| Script | Figure |
| --- | --- |
| `plot_training_curves.py` | `figures/<experiment>/training_curves.png`: training loss and validation RMSE |
| `plot_maps.py` | `figures/<experiment>/maps.png`: one test pass per region; `--all-passes` for every test pass |
| `plot_errors.py` | `figures/<experiment>/errors.png`: RMSE per test period and per distance to the nadir |
| `plot_spectra.py` | `figures/<experiment>/spectra_global.png` (PSD, spectral score, effective resolution) and `spectra_distance_<region>.png` |
| `plot_example.py` | `figures/general/example_input_target.png`: the input (nadir) and the target (KaRIn) of one example |
| `plot_anomaly_principle.py` | `figures/anomalies/anomaly_principle.png`: reference, input, output and product of the anomaly network on one test pass |
| `plot_anomaly_example.py` | `figures/anomalies/anomaly_example.png`: what the anomaly network gets, predicts and should predict |
| `plot_references.py` | `figures/general/references_1_nadir.png` and `references_2_nadirs.png`: the original NeurOST without and with SST, with the tracks given to the network, on the test passes of `plot_maps.py` |
| `plot_patch_map.py`, `plot_calendar.py`, `plot_error_vs_track_days.py` | `figures/general/`: regions and patches, calendar, error against the number of days of tracks |

## Main results

Test RMSE under the swath, Gulf Stream, mean of 3 seeds: the fine-tuning lowers the error of a 1-nadir map from 12.52 to 11.66 cm (SSH only) and from 9.28 to 6.51 cm (with SST). Starting from the 2-nadir + SST reference map
(4.39 cm), learning the anomalies gives 4.10 cm (−6.5 %), mostly within 35 km of the nadir track. The effective resolution near the nadir goes from 87 to 77 km at best, while SWOT resolves about 20 km.

## References

- Martin, S. A., Manucharyan, G. E. and Klein, P. (2024). Deep learning improves global satellite observations of ocean
  eddy dynamics. *Geophysical Research Letters*, 51(17), e2024GL110059. https://doi.org/10.1029/2024GL110059
- Ballarotta, M. et al. (2019). On the resolutions of ocean altimetry maps. *Ocean Science*, 15(4), 1091–1109.
  https://doi.org/10.5194/os-15-1091-2019
