"""Loaded by Python at start (PYTHONPATH), so that the upstream scripts can stay unchanged.

DEMO_HOUSE  "split:index" of ProcTHOR-10k, or the name of an ArchitecTHOR scene, used in place of the
            house written in the script (train:3).
DEMO_SHOW   folder that receives the pictures of cv2.imshow; cv2.waitKey does not wait.
The house data set is read from the copy in the image (offline), and AI2-THOR uses its headless build.
"""
import os


class SceneName(str):
    """Scene name with the method keys(), which the upstream script calls on every house."""

    def keys(self):
        return []


class OneHouse:
    """Returns the chosen house for every index."""

    def __init__(self, dataset, name):
        if name.startswith("ArchitecTHOR"):
            self.house = SceneName(name)
            return
        split, index = name.split(":")
        self.house = dataset[split][int(index)]

    def __getitem__(self, _):
        return self.house


def patch_prior():
    import prior
    upstream_load = prior.load_dataset

    def load_dataset(name, **kwargs):
        dataset = upstream_load(name, offline=True, **kwargs)
        if os.environ.get("DEMO_HOUSE"):
            house = OneHouse(dataset, os.environ["DEMO_HOUSE"])
            return {"train": house, "val": house, "test": house}
        return dataset

    prior.load_dataset = load_dataset


def patch_thor():
    from ai2thor.controller import Controller
    upstream_init = Controller.__init__

    def init(self, *args, **kwargs):
        upstream_init(self, *args, **{**kwargs, "platform": "CloudRendering"})

    Controller.__init__ = init


def patch_windows(folder):
    import cv2

    def imshow(name, image):
        cv2.imwrite(os.path.join(folder, name.split(" ")[0] + ".png"), image)

    cv2.imshow = imshow
    cv2.waitKey = lambda *_: -1


if os.environ.get("DEMO_SHOW"):
    patch_prior()
    patch_thor()
    patch_windows(os.environ["DEMO_SHOW"])
