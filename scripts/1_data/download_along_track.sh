#!/bin/bash
# Download the along-track SSH of the two altimeters we use, SWOT nadir (swon) and Sentinel-6 LR (s6a-lr), into
# $NEUROST_DIR/input_data/cmems_sla/, in place of the files given by NeurOST's src/downloaders.py.
#
# Why: after 14/06/2024, downloaders.py only takes near-real-time files, which have no s6a-lr and an older version of
# swon (about 2.4 cm away from the SWOT L3 v3.0 nadir). We use delayed-time files wherever they existed in our runs:
#   swon    delayed time until 19/11/2024, near real time from 20/11/2024 to 31/07/2025
#   s6a-lr  delayed time from 01/07/2023 to 31/07/2025
# The other altimeters are not downloaded: they are left out of all our inputs.
#
# Needs a Copernicus Marine account (copernicusmarine login) and about 1 GB.
# Usage, from the root of the repository:  bash scripts/1_data/download_along_track.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
NEUROST_DIR="${NEUROST_DIR:-$REPO/../NeurOST}"         # clone of NeurOST (see scripts/paths.py)
[ -d "$NEUROST_DIR/input_data" ] || { echo "NeurOST input_data not found in $NEUROST_DIR: set NEUROST_DIR"; exit 1; }
SLA="$NEUROST_DIR/input_data/cmems_sla"

# Start from empty folders, and empty NeurOST's cache of the along-track data (it does not look at cmems_sla/ again).
rm -rf "$SLA/swon" "$SLA/s6a-lr" "$NEUROST_DIR/input_data/sla_cache"

get() {  # get <CMEMS dataset> <folder> <months...>: one daily file per day, month by month
  for month in "${@:3}"; do
    echo "$2 $month"
    copernicusmarine get -i "$1" --filter "*/$month/*.nc" -o "$SLA/$2" --no-directories --skip-existing
  done
}
get cmems_obs-sl_glo_phy-ssh_my_swon-l3-duacs_PT1S   swon   2023/{07..12} 2024/{01..11}
get cmems_obs-sl_glo_phy-ssh_nrt_swon-l3-duacs_PT1S  swon   2024/{11..12} 2025/{01..07}
get cmems_obs-sl_glo_phy-ssh_my_s6a-lr-l3-duacs_PT1S s6a-lr 2023/{07..12} 2024/{01..12} 2025/{01..07}

# Keep one swon file per day, as in our runs: delayed time until 19/11/2024, near real time from 20/11/2024.
for f in "$SLA"/swon/*.nc; do
  day=$(basename "$f" | cut -d_ -f7)
  case $(basename "$f") in
    dt_*)  if [ "$day" -gt 20241119 ]; then rm "$f"; fi ;;
    nrt_*) if [ "$day" -lt 20241120 ]; then rm "$f"; fi ;;
  esac
done
echo "done: $(ls "$SLA/swon" | wc -l) swon files, $(ls "$SLA/s6a-lr" | wc -l) s6a-lr files in $SLA"
