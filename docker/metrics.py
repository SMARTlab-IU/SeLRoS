"""IoU and MSIoU of the paper (Sec. V-B), computed from the released images.

The repository has no evaluation code, so this file is not the authors'.
"""
import os
import re

import numpy as np
from PIL import Image

MIN_ROOM_PIXELS = 1000  # smallest true room: 1795 px; largest anti-aliasing colour: 202 px


def load_codes(path):
    """Image as one integer per pixel (0xRRGGBB)."""
    rgb = np.array(Image.open(path).convert("RGB")).astype(np.int64)
    return rgb[..., 0] * 65536 + rgb[..., 1] * 256 + rgb[..., 2]


def listed_colours(path):
    """Colours of the segments, from NN_bgr_centers.txt."""
    with open(path, encoding="utf-8") as handle:
        found = re.findall(r"B: (\d+), G: (\d+), R: (\d+)", handle.read())
    return [int(r) * 65536 + int(g) * 256 + int(b) for b, g, r in found]


def room_masks(codes):
    """Ground truth: every colour with enough pixels, except black."""
    colours, counts = np.unique(codes, return_counts=True)
    return [codes == c for c, n in zip(colours, counts) if c != 0 and n >= MIN_ROOM_PIXELS]


def segment_masks(codes, colours):
    """Segments; the white border pixels and blue centre marks are in no segment."""
    masks = [codes == c for c in colours]
    return [m for m in masks if m.any()]


def iou_table(rooms, segments):
    """IoU of every true room (rows) with every segment (columns)."""
    table = np.zeros((len(rooms), len(segments)))
    for i, room in enumerate(rooms):
        for j, seg in enumerate(segments):
            inter = np.count_nonzero(room & seg)
            if inter:
                table[i, j] = inter / np.count_nonzero(room | seg)
    return table


def best_iou(table):
    """IoU, usual reading: best segment for every true room, mean over the rooms."""
    return float(table.max(axis=1).mean())


def rank_weights(count):
    """Delta alpha of the paper: 1.0, 0.9, ... and never below 0.1."""
    return np.maximum(1.0 - 0.1 * np.arange(count), 0.1)


def msiou(table):
    """MSIoU exactly as printed in Eq. 1 of the paper."""
    return float((np.sort(table, axis=1)[:, ::-1] * rank_weights(table.shape[1])).sum(axis=1).mean())


def load_environment(data, index):
    """(true rooms, VRF segments, SeLRoS segments) of one environment."""
    colours = listed_colours(os.path.join(data, "vrf", f"{index:02d}_bgr_centers.txt"))
    truth = load_codes(os.path.join(data, "ground_truth", f"{index:02d}_ground_truth.png"))
    vrf = load_codes(os.path.join(data, "vrf", f"{index:02d}_segmented.png"))
    selros = load_codes(os.path.join(data, "selros", f"{index:02d}_output.png"))
    return room_masks(truth), segment_masks(vrf, colours), segment_masks(selros, colours)
