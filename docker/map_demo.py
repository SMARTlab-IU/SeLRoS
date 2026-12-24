"""Demo 2: the released run_get_2d_map.py, unchanged, in AI2-THOR (needs an NVIDIA GPU with Vulkan).

Every house of docker/houses.json is simulated. The 2D map is compared with the free space (not black)
of the released map of the same environment.

    python docker/map_demo.py [environment ...]      # "16=train:58" tries another house for environment 16
"""
import json
import os
import subprocess
import sys
import tempfile

import metrics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEEDED = 0.95


def run_house(house, folder):
    env = dict(os.environ, DEMO_HOUSE=house, DEMO_SHOW=folder,
               PYTHONPATH=os.path.join(ROOT, "docker", "hook"), MPLBACKEND="Agg")
    with open(os.path.join(folder, "run.log"), "w", encoding="utf-8") as log:
        return subprocess.run([sys.executable, os.path.join(ROOT, "run_get_2d_map.py")], cwd=folder,
                              env=env, stdout=log, stderr=subprocess.STDOUT, timeout=600, check=False).returncode


def compare(index, folder):
    made = metrics.load_codes(os.path.join(folder, "_2d_map.png")) > 0
    released = metrics.load_codes(os.path.join(ROOT, "data", "vrf", f"{index:02d}_segmented.png")) > 0
    if made.shape != released.shape:
        return made.shape, released.shape, None, None
    iou = float((made & released).sum() / (made | released).sum())
    return made.shape, released.shape, iou, int((made != released).sum())


def main():
    with open(os.path.join(ROOT, "docker", "houses.json"), encoding="utf-8") as handle:
        houses = {int(k): v for k, v in json.load(handle).items()}
    for argument in sys.argv[1:]:
        if "=" in argument:
            houses[int(argument.split("=")[0])] = argument.split("=")[1]
    chosen = [int(a.split("=")[0]) for a in sys.argv[1:]] or sorted(houses)
    base = os.environ.get("DEMO_OUT") or tempfile.mkdtemp()
    good = 0
    for index in chosen:
        folder = os.path.join(base, f"{index:02d}")
        os.makedirs(folder, exist_ok=True)
        code = run_house(houses[index], folder)
        if not os.path.exists(os.path.join(folder, "_2d_map.png")):
            print(f"[demo] {index:02d} {houses[index]}: no map, exit code {code}, see {folder}/run.log")
            continue
        made, released, iou, differ = compare(index, folder)
        good += iou is not None and iou >= NEEDED
        text = "different size" if iou is None else f"free-space IoU {iou:.4f}, {differ} pixels differ"
        print(f"[demo] {index:02d} {houses[index]}: map {made}, released {released}, {text}", flush=True)
    print(f"[demo] {good} of {len(chosen)} maps have the released size and IoU >= {NEEDED}; files in {base}")
    print(f"[demo] RESULT: {'PASS' if good == len(chosen) else 'FAIL'}")
    return 0 if good == len(chosen) else 1


if __name__ == "__main__":
    sys.exit(main())
