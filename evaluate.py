"""Measure blank-candidate errors and the cost of manual review."""
import json
import numpy as np
import cv2 as cv
from inspect_pages import analyze
from fixtures import sample


def benchmark():
    rows = {}
    for kind in ("blank","speckle","stripe","invoice","pencil","stamp","edge"):
        counts = dict(global_blank=0, candidate=0, review=0, content=0)
        for seed in range(100,116):
            im = sample(kind,seed)
            gray = cv.cvtColor(im, cv.COLOR_RGB2GRAY)
            counts["global_blank"] += int(np.mean(gray<180)<.005)
            label = analyze(im)["label"]
            counts[{"Blank candidate":"candidate","Review":"review","Content":"content"}[label]] += 1
        rows[kind] = counts
    return rows


if __name__ == "__main__":
    print(json.dumps(benchmark(),indent=2))
