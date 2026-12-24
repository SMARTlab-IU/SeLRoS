# Which house is each environment?

The data in `data/` do not name the houses. This list was found by comparison and is not from the authors. `houses.json` has the
same list for `map_demo.py`.

- `train:3` is `prior.load_dataset("procthor-10k")["train"][3]` (revision 439193522244 of ProcTHOR-10k; the index starts at 0).
- `ArchitecTHOR-Test-00` is a scene name of AI2-THOR 5.0.0: `controller.reset("ArchitecTHOR-Test-00")`.
- **2D map**: result of the released `run_get_2d_map.py` for this house, compared with the free space (all pixels that are not black) of
  `data/vrf/NN_segmented.png`. "Identical" means the same image size and every pixel equal. The map shows every piece of
  furniture as a hole, so a wrong house would hardly give an identical map.
- **Rooms**: number of rooms in the house file, and number of rooms in the ground-truth map of the authors.

| Environment | House | 2D map | Rooms: house / ground truth | Certainty |
| --- | --- | --- | --- | --- |
| 01 | `train:3` | identical | 4 / 4 | very high |
| 02 | `train:4` | identical | 4 / 4 | very high |
| 03 | `train:7` | identical | 4 / 4 | very high |
| 04 | `train:9` | identical | 2 / 2 | very high |
| 05 | `train:10` | identical | 5 / 5 | very high |
| 06 | `train:11` | identical | 2 / 2 | very high |
| 07 | `train:15` | identical | 4 / 4 | very high |
| 08 | `train:18` | identical | 4 / 4 | very high |
| 09 | `train:19` | identical | 5 / 5 | very high |
| 10 | `train:32` | identical | 3 / 3 | very high |
| 11 | `train:35` | identical | 4 / 3 | very high, see note |
| 12 | `train:38` | identical | 3 / 3 | very high |
| 13 | `train:45` | identical | 3 / 3 | very high |
| 14 | `train:47` | identical | 3 / 3 | very high |
| 15 | `train:50` | identical | 3 / 3 | very high |
| 16 | `train:58` | identical | 3 / 4 | very high, see note |
| 17 | `train:69` | IoU 0.9994, same size | 4 / 4 | very high, see note |
| 18 | `train:73` | identical | 4 / 4 | very high |
| 19 | `train:77` | identical | 4 / 4 | very high |
| 20 | `train:86` | identical | 4 / 4 | very high |
| 21 | `ArchitecTHOR-Test-00` | identical | - / 4 | very high |
| 22 | `ArchitecTHOR-Test-01` | identical | - / 6 | very high |
| 23 | `ArchitecTHOR-Test-02` | identical | - / 6 | very high |
| 24 | `ArchitecTHOR-Test-03` | identical | - / 6 | very high |
| 25 | `ArchitecTHOR-Test-04` | identical | - / 7 | very high |
| 26 | `ArchitecTHOR-Val-00` | identical | - / 5 | very high |
| 27 | `ArchitecTHOR-Val-01` | identical | - / 9 | very high |
| 28 | `ArchitecTHOR-Val-02` | identical | - / 7 | very high |
| 29 | `ArchitecTHOR-Val-03` | identical | - / 7 | very high |
| 30 | `ArchitecTHOR-Val-04` | identical | - / 5 | very high |

Notes:

- **11 and 16**: the floor plan alone did not decide these two, because the ground truth divides the space differently from the house file. In 11,
  the open kitchen and living room of house 35 are one room. In 16, the L-shaped bedroom of house 58 is divided into two rooms. The
  2D maps are identical, so the houses are as certain as the others.
- **17**: the map has the same size and differs in 150 of about 250 000 pixels of free space (IoU 0.9994). The reason was not looked for.
- The house files of ArchitecTHOR are inside the simulator, so their number of rooms was not compared.
- In environments 1 to 20 the index of the house always increases, and 21 to 30 are the five Test and the five Val scenes in order. This was
  noticed during the search. It fits the list, but it is not independent evidence for 11 and 16, which were first chosen with its help.
