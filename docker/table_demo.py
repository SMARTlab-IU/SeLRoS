"""Demo 1: accuracy of the released maps, and the released Room Information Interpreter.

Part 1 (evaluation code is ours, maps are the authors'): IoU and MSIoU of the VRF and SeLRoS maps
of the 30 environments, next to Table I of the paper.
Part 2 (authors' code): room_info_interpreter.py on the 30 VRF maps; its output is compared with
the numbers in data/object_information.

The exit code tells whether the released material works: all maps are read, every SeLRoS map is a merge of
VRF segments, and part 2 agrees. Whether part 1 is within the limit of Table I is printed, but it changes
the exit code only with STRICT=1.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np

import metrics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PAPER = (61.89, 51.56, 69.98, 57.73)  # Table I: VRF IoU, MSIoU; SeLRoS IoU, MSIoU
TOLERANCE = 1.0
COUNT = 30


def one_to_one(table):
    """Alternative IoU: no segment may serve two rooms (greedy, highest IoU first)."""
    left = table.copy()
    total = 0.0
    for _ in range(min(table.shape)):
        i, j = np.unravel_index(left.argmax(), left.shape)
        total += max(left[i, j], 0.0)
        left[i, :] = -1
        left[:, j] = -1
    return total / table.shape[0]


def weight_per_room(table):
    """Alternative MSIoU: one segment per room, and the weight 1.0, 0.9, ... falls from one room to the next.

    The result depends on the order of the rooms, which is not known. This is the mean over all orders.
    """
    return one_to_one(table) * float(np.mean(metrics.rank_weights(table.shape[0])))


def is_merge(vrf, selros):
    """Is every VRF segment completely inside one SeLRoS segment?"""
    return all(any(not np.any(v & ~s) for s in selros) for v in vrf)


def best_merge(rooms, vrf):
    """Reference: merge the VRF segments with the ground truth in hand (majority room)."""
    groups = {}
    for seg in vrf:
        owner = int(np.argmax([np.count_nonzero(seg & room) for room in rooms]))
        groups[owner] = groups.get(owner, np.zeros_like(seg)) | seg
    return list(groups.values())


def part_one():
    rows, merged = [], 0
    print("[demo] env rooms | segments VRF SeLRoS | VRF IoU MSIoU | SeLRoS IoU MSIoU  (%)")
    for index in range(1, COUNT + 1):
        rooms, vrf, selros = metrics.load_environment(DATA, index)
        tables = [metrics.iou_table(rooms, s) for s in (vrf, selros, best_merge(rooms, vrf))]
        row = [100 * f(t) for t in tables for f in (metrics.best_iou, metrics.msiou, one_to_one, weight_per_room)]
        rows.append(row)
        merged += is_merge(vrf, selros)
        print(f"[demo]  {index:02d}   {len(rooms)}   |      {len(vrf):2d}    {len(selros)}       |"
              f" {row[0]:6.2f} {row[1]:6.2f} | {row[4]:6.2f} {row[5]:6.2f}")
    rows = np.array(rows)
    mean = rows.mean(axis=0)
    change = rows[:, 4] - rows[:, 0]
    print(f"[demo] SeLRoS map is a pure merge of VRF segments: {merged}/{COUNT}")
    print(f"[demo] IoU SeLRoS vs VRF: higher in {np.sum(change > 1e-6)}, equal in "
          f"{np.sum(np.abs(change) <= 1e-6)}, lower in {np.sum(change < -1e-6)} environments")
    print("[demo] mean of 30             VRF IoU  MSIoU   SeLRoS IoU  MSIoU")
    print("[demo] paper, Table I          %6.2f %6.2f      %6.2f %6.2f" % PAPER)
    ours = (mean[0], mean[1], mean[4], mean[5])
    print("[demo] here, best IoU, Eq. 1   %6.2f %6.2f      %6.2f %6.2f" % ours)
    print("[demo] here, other reading *   %6.2f %6.2f      %6.2f %6.2f" % (mean[2], mean[3], mean[6], mean[7]))
    print("[demo] * one segment per room, weight falls from room to room; found after the first result, not the criterion")
    print("[demo] merge with truth known (upper reference): IoU %.2f, one-to-one %.2f" % (mean[8], mean[10]))
    return all(abs(a - b) <= TOLERANCE for a, b in zip(ours, PAPER)), merged == COUNT


def numbers_only(path):
    """Lines of an information file without the detected objects."""
    with open(path, encoding="utf-8") as handle:
        lines = [re.sub(r",? *Observed Object.*", "", line).strip() for line in handle]
    return [line for line in lines if line]


def part_two(folder):
    same_files = same_rooms = rooms = 0
    for index in range(1, COUNT + 1):
        image = os.path.join(folder, f"{index:02d}_segmented.png")
        shutil.copy(os.path.join(DATA, "vrf", f"{index:02d}_segmented.png"), image)
        colours = os.path.join(DATA, "vrf", f"{index:02d}_bgr_centers.txt")
        subprocess.run([sys.executable, os.path.join(ROOT, "room_info_interpreter.py"),
                        "--input1", image, "--input2", colours], check=True)
        ours = numbers_only(os.path.splitext(image)[0] + ".txt")
        theirs = numbers_only(os.path.join(DATA, "object_information",
                                           f"{index:02d}_segmented_with_object_list.txt"))
        same_files += ours == theirs
        rooms += len(theirs) - 1
        same_rooms += len(set(ours[1:]) & set(theirs[1:]))
        for line in sorted(set(theirs) ^ set(ours)):
            print(f"[demo] {index:02d} differs ({'released' if line in theirs else 'here'}): {line}")
    print(f"[demo] interpreter: {same_files}/{COUNT} files and {same_rooms}/{rooms} segments equal the released text")
    return same_files == COUNT


def main():
    table_ok, merge_ok = part_one()
    folder = os.environ.get("DEMO_OUT")
    if folder:
        text_ok = part_two(folder)
    else:
        with tempfile.TemporaryDirectory() as temporary:
            text_ok = part_two(temporary)
    works = merge_ok and text_ok
    print(f"[demo] criterion 1, Table I (best IoU, Eq. 1) within {TOLERANCE} point: {'PASS' if table_ok else 'FAIL'}")
    print(f"[demo] criterion 2, interpreter equal to the released text: {'PASS' if text_ok else 'FAIL'}")
    print(f"[demo] released maps and interpreter work: {'yes' if works else 'NO'} (this sets the exit code)")
    if os.environ.get("STRICT") == "1":
        return 0 if works and table_ok else 1
    return 0 if works else 1


if __name__ == "__main__":
    sys.exit(main())
