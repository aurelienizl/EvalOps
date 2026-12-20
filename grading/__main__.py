"""Check an independent catalog or run a teacher's reference solution."""

import argparse
from pathlib import Path

import yaml

from .content import catalog
from .grader import check_solution
from .images import build_images

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("catalog", type=Path)
parser.add_argument("exercise", nargs="?")
parser.add_argument("solution", nargs="?", type=Path)
args = parser.parse_args()
try:
    images = {}
    tasks = catalog(args.catalog, images=images)
    if args.exercise is None:
        print(f"{len(tasks)} exercises validated")
    else:
        if not args.solution:
            parser.error("provide a solution directory")
        build_images(images, tasks[args.exercise]["recipe"]["image"])
        score = check_solution(tasks[args.exercise], args.solution)
        raise SystemExit(0 if score == 100 else 1)
except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as exc:
    parser.error(str(exc))
