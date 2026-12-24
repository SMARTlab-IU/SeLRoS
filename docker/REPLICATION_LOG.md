---
venue: IROS
year: 2024
repo: SMARTlab-Purdue__SeLRoS
url: https://github.com/SMARTlab-Purdue/SeLRoS
commit: 7c39030
paper: Semantic Layering in Room Segmentation via LLMs
languages: Python
ros: none
upstream_docker: none
replication_files: Dockerfile, .dockerignore, docker/table_demo.py, docker/map_demo.py, docker/metrics.py, docker/houses.json, docker/ENVIRONMENTS.md, docker/hook/sitecustomize.py
base_image: python:3.9-slim-bookworm
gpu_required: "optional (the released maps are evaluated on the CPU; making the 2D maps again needs an NVIDIA GPU with Vulkan)"
data: "bundled (30 environments); only for the optional 2D maps: ProcTHOR-10k houses (63 MB) and the AI2-THOR 5.0.0 build (836 MB), downloaded by the build stage simulator"
demo: "Table I recomputed from the released maps of the 30 environments, and the released interpreter run on the 30 VRF maps"
run_command: "docker build -t selros . && docker run --rm selros"
result: partial
result_detail: "Paid LLM not used. Released maps, 30 environments: IoU VRF 64.8, SeLRoS 72.7 (Table I: 61.9, 70.0), gain +7.9 (paper +8.1); MSIoU by Eq. 1 79.5, 78.4 (Table I: 51.6, 57.7), criterion not met. Another reading, found afterwards (one segment per room, weight falls from room to room): IoU 61.8, 68.8, MSIoU 51.2, 57.2. Released code: interpreter equal to the released text 30/30, 2D map script gives the released maps 30/30 (IoU >= 0.999)"
fixes: "prior and scipy missing in the requirements; packages resolved as of March 2024; unused procthor left out (its dependency python-sat does not install without a compiler); headless AI2-THOR; cv2.imshow and waitKey replaced from outside; houses of the 30 environments identified; own IoU/MSIoU code"
image_size: "0.68 GB (optional stage simulator: 2.24 GB)"
build_minutes: 1
date: "2026-12-24"
---

## Summary

SeLRoS cuts a 2D map into segments with a Voronoi Random Field (VRF), asks a language model for the name of each segment, and merges
segments with the same name. The language model is a paid service and was not used. The repository has the final maps of the authors for all 30
environments, so Table I was recomputed from them:

- **IoU: the improvement is confirmed, the exact numbers are not.** +7.9 points against +8.1 in the paper, but both values are about 3 points higher
  than in Table I. The paper does not say how the IoU of a map is computed. If each segment may serve only one room, the values are 61.8 and 68.8,
  close to the paper (61.9 and 70.0).
- **MSIoU: not reproduced with Eq. 1 as we read it.** It gives much higher values, and with it SeLRoS is slightly *worse* than VRF.
  Another reading, found afterwards, comes close to all four numbers (see the reviewer note): 61.8 / 51.2 for VRF and 68.8 / 57.2 for SeLRoS.
- The criterion, fixed before the first computation, asked for all four numbers within 1 point: **FAIL**. It was not changed.
- **The released code works.** The interpreter gives exactly the released text for all 30 maps. The 2D map script gives the released map for all
  30 houses, after the houses were identified.

Table II (accuracy of the room names) cannot be checked: the names given by the language model are not released. The result is **partial**.

## Repository

- `room_info_interpreter.py`: area, size and adjacency of the segments. `run_get_2d_map.py`: 2D map and top view of one house in AI2-THOR.
  `run_get_scenes.py`: four views from one position. `LLMs Prompt.txt`: the two prompts.
- `data/`: ground truth, VRF maps, detected objects, final SeLRoS maps and top views of 30 environments.
- Not included: VRF, object detection (Detic), calls to the language model, merging, metrics, scene classifier, the other three
  segmentation methods of Table I, and the name of the language model.

## Steps

1. **Paper.** arXiv 2403.12920v1 (the published version was not compared). Target: Table I, rows VRF and SeLRoS.
2. **Criterion**, written before any metric was computed: all four numbers within 1.0 point, with IoU = best segment for each true room, mean
   over the rooms, then over the environments, and MSIoU as in Eq. 1. It also said that other definitions could be tried afterwards, but
   chosen only on Fig. 6 (Environment 1) and never to turn a FAIL into a PASS. It was not changed. The criterion for the simulator part
   was added later, before that part was run.
3. **First computation: FAIL** (table below).
4. **Other definitions.** Fig. 6 prints IoU and MSIoU for five methods, and its maps can be extracted from the PDF. About 1150 combinations
   (overlap measure, assignment, weighting, with or without background) were compared with these ten numbers. None fits: the best are up
   to 2.5 points off for IoU and 1.4 for MSIoU, and the two chosen this way miss Table I by 7 and 11 points. So the definition used by the
   authors is not known. With so many combinations, single matches with Table I alone mean nothing. The one-to-one IoU is
   shown because it is a common definition, but it was picked after seeing the results, and it does not fit Fig. 6 (39.0 for VRF, paper 50.5).
5. **Image.** `procthor` needs `python-sat`, which has only pre-releases and in the version of March 2024 had to be compiled. No script imports `procthor`, so
   it was left out. `prior` calls git for each load and failed for other container users ("Not in a Git repository"): `safe.directory` was set.
6. **Interpreter** on copies of the 30 VRF maps (it writes next to its input).
7. **Which houses?** (list and evidence in `ENVIRONMENTS.md`) The repository does not say. The floor plans of the 12,000 houses of ProcTHOR-10k were compared with the ground truth. Environments 1 to 20
   fit training houses with increasing index (3, 4, 7, ... 86). For 11 and 16 the fit was poor, so houses 35 and 58 were chosen by index and size and then confirmed
   in the simulator (the reason for the poor fit is in the reviewer note). Environments 21 to 30 fit no house; a comment in the code led to the ArchitecTHOR scenes (Test-00 to 04, Val-00 to 04).
8. **2D maps.** `run_get_2d_map.py`, unchanged, for the 30 houses. `docker/hook` chooses the house and replaces the windows.
9. **Views.** `run_get_scenes.py`, unchanged, at its default position. This is the centre of segment 10 of Environment 1, and the four pictures show a
   toilet, a sink and a painting, as in the released object list of that segment.

## Result

Final part of the first version of the default demo:

```
[demo] SeLRoS map is a pure merge of VRF segments: 30/30
[demo] IoU SeLRoS vs VRF: higher in 23, equal in 5, lower in 2 environments
[demo] mean of 30             VRF IoU  MSIoU   SeLRoS IoU  MSIoU
[demo] paper, Table I           61.89  51.56       69.98  57.73
[demo] here, best IoU, Eq. 1    64.82  79.47       72.70  78.43
[demo] here, one-to-one IoU     61.76      -       68.77      -
[demo] merge with truth known (upper reference): IoU 76.01, one-to-one 73.06
[demo] interpreter: 30/30 files and 198/198 segments equal the released text
[demo] part 1, Table I within 1.0 point: FAIL
[demo] part 2, interpreter equal to the released text: PASS
[demo] RESULT: FAIL
```

| Mean of 30 environments, % | Paper, Table I | Criterion definition | One-to-one IoU |
| --- | --- | --- | --- |
| VRF IoU | 61.89 | 64.82 | 61.76 |
| SeLRoS IoU | 69.98 | 72.70 | 68.77 |
| Gain in IoU | +8.09 | +7.88 | +7.01 |
| VRF MSIoU | 51.56 | 79.47 | - |
| SeLRoS MSIoU | 57.73 | 78.43 | - |

**Eq. 1, read in this way, and Table I do not agree.** In Eq. 1 the best segment has weight 1.0 and the others only add to it. So MSIoU can never be lower than
the IoU of the best segment, and it is lower in all rows of Table I. Eq. 1 also rewards extra segments instead of punishing them: a room cut in two
halves gets 0.5 + 0.9 x 0.5 = 0.95. That is why VRF is ahead with it.

"Merge with truth known" joins the VRF segments that belong mostly to the same true room. The authors' maps recover about 70 % of this
possible gain in IoU (7.9 of 11.2 points). SeLRoS lowers the IoU in environments 2 and 5, and changes nothing in 4, 8, 9, 15 and 21.

2D maps with the released script (4 of the 30 lines and the end):

```
[demo] 01 train:3: map (505, 705), released (505, 705), free-space IoU 1.0000
[demo] 17 train:69: map (730, 520), released (730, 520), free-space IoU 0.9994
[demo] 21 ArchitecTHOR-Test-00: map (375, 325), released (375, 325), free-space IoU 1.0000
[demo] 30 ArchitecTHOR-Val-04: map (455, 475), released (455, 475), free-space IoU 1.0000
[demo] 30 of 30 maps have the released size and IoU >= 0.95
[demo] RESULT: PASS
```

29 of the 30 maps are identical in free space to the released VRF maps, environment 17 has an IoU of 0.9994.

## How to reproduce

```bash
git clone -b osrr-docker https://github.com/OpenSourceRoboticsRepos/SMARTlab-Purdue__SeLRoS.git
cd SMARTlab-Purdue__SeLRoS

# Table I and the interpreter (CPU, less than a minute). STRICT=1 also asks for Table I in the exit code
docker build -t selros .
docker run --rm selros

# Optional: 2D maps of the 30 houses (NVIDIA GPU with Vulkan; downloads 900 MB; add numbers for single environments)
docker build --target simulator -t selros:simulator .
docker run --rm --gpus all -e NVIDIA_DRIVER_CAPABILITIES=all selros:simulator
docker run --rm --gpus all -e NVIDIA_DRIVER_CAPABILITIES=all selros:simulator python docker/map_demo.py 1 16
```

## Limitations / notes

- The evaluation code is ours. It could not be checked against an output of the authors, and it does not reproduce Fig. 6.
- The final maps are the authors' recorded output. That their language model gives these maps was not tested.
- Not covered: Table II, the Morphological, Distance and Voronoi rows of Table I (no maps released for the 30 environments), VRF, and Detic.
- True rooms are the colours with at least 1000 pixels; the other colours are blurred edges (at most 202 pixels each). White border pixels and
  blue centre marks belong to no segment.
- `cv2.waitKey(0)` in the two simulator scripts needs a display and a key press. The files in `docker/hook` replace it.
- The server of the simulator file can be slow (20 kB/s to 1.6 MB/s per connection). The file was fetched in parts, and the build used this local copy
  (same SHA-256). `build_minutes` is for the default build, which does not need it.

## Reviewer note (2026-12-24)

Repeated on a second computer before offering the files to the authors.

- **Same result.** The image was built again from scratch. The default demo gives the same numbers in every line. The criterion still fails.
- **IoU and MSIoU checked with a second script** that shares no code with `docker/metrics.py`: 64.82 / 72.70 (best segment for each room),
  61.76 / 68.77 (one segment per room; 61.80 / 68.78 with an optimal instead of a greedy assignment), and 79.47 / 78.43 for Eq. 1. The paper does not say which IoU it uses.
- **Eq. 1.** The formula and its text were read again from the page image of the arXiv version. The published version is not public, so it was not compared.
  Read literally, the weights 1.0, 0.9, ... go over the segments of one room, and MSIoU is at least the IoU of the best segment. We looked for a reading that
  makes Table I possible:
  - Dividing the sum by the number of segments, or by the sum of the weights, does lower MSIoU below IoU, but the values do not fit
    (for example 39.9 / 48.6 and 42.1 / 50.2 with all overlapping segments, 52.5 / 66.4 and 53.6 / 66.6 with the segments that lie mostly in the room). The same holds for the best
    IoU multiplied by the weight of the last match (56.4 / 66.5).
  - In Table I the ratio MSIoU / IoU is nearly the same for all five methods: 0.828, 0.831, 0.838, 0.833, 0.825. This suggests a factor that depends on the
    environments and not on the segmentation. **If each room gets one segment, and the weight falls from one room to the next**, this factor is the mean
    weight over the rooms: 0.827 for the 30 ground-truth maps (2 to 9 rooms, 4.5 on average).
  - This reading gives:

    | Mean of 30 environments, % | VRF IoU | VRF MSIoU | SeLRoS IoU | SeLRoS MSIoU |
    | --- | --- | --- | --- | --- |
    | Table I | 61.89 | 51.56 | 69.98 | 57.73 |
    | One segment per room, mean over all orders of the rooms | 61.76 | 51.17 | 68.77 | 57.19 |

    With an order that does not depend on the IoU (position in the image, colour, size), MSIoU is 51.0 to 51.6 for VRF and 56.6 to 57.8 for SeLRoS. With the best
    room first, which is closer to the words of the paper, it is 53.7 / 59.8.
  - It is a guess, made with the results in view, and the SeLRoS IoU would still miss the limit of 1 point (1.2 lower). It does not explain Fig. 6 either: the IoU printed
    there for VRF (50.46) is not reached with rooms only (39.0). It is nearly reached when the black background counts as one more room
    (50.9 for VRF, 69.7 for SeLRoS; paper 70.42), but then Table I does not fit (69.1 / 74.5). The authors will know.
- **Houses of environments 11 and 16.** The reason for the poor fit of the floor plans is that the ground truth divides the space differently: two open rooms are joined in 11, one bedroom is
  divided in 16. All entries are in `ENVIRONMENTS.md`.
- **`requirments.txt`.** Installed in a clean Python 3.9 with a compiler, with the packages of March 2024 and of today, it brings all packages that the scripts import, except
  `prior` and `scipy`. (The first version of this log also counted OpenCV and Matplotlib, because it had left out `procthor`, which brings Matplotlib.)
- **Changes to the files.** The default image no longer contains the simulator, which only the 2D maps need; it is an optional build stage now (0.7 GB instead of
  2.3 GB). The demo prints the result of each criterion, with the same limits, and also the other reading. Its exit code
  only tells if the released maps and the interpreter work; `STRICT=1` gives the old rule, which fails. `map_demo.py` now needs all chosen maps to agree for
  `PASS` (before, one was enough; all 30 agreed) and prints the number of pixels that differ. An experiment with a free language model in place of the paid one is
  not included, because it says nothing about the paper.
- **2D maps.** The optional stage was built and run on all 30 houses (NVIDIA GPU, 6 minutes): 29 maps are equal to the released ones in every pixel of free space, and in environment
  17 150 pixels differ. A software Vulkan driver (llvmpipe) was tried too, but this build of the simulator does not accept it, so a GPU is needed.
