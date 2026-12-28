"""Run python -m scripts.build from the main checkout with geo and mihomo on PATH."""

import argparse
import json
from pathlib import Path
import re
import tempfile

from .dat import load_categories
from .geo import build_geo
from .index import geo_index, rules_index
from .rules import build_rules


DEFAULT_REPOSITORY = "jklolixxs/proxy-rules"
DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "configs/categories.json"


def build(output: Path, config: Path, repository: str, geo: str, mihomo: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("repository must be owner/name")
    selection = json.loads(config.read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    for branch in ("release-geo", "release-rules"):
        if (output / branch).exists():
            raise FileExistsError(f"choose a fresh output directory: {output / branch}")

    # Failed downloads, conversions and index checks leave no publishable snapshot.
    with tempfile.TemporaryDirectory(dir=output) as staging:
        databases = Path(staging) / "release-geo"
        providers = Path(staging) / "release-rules"
        build_geo(databases, geo)
        categories = load_categories(databases, selection)
        mrs_digests = build_rules(providers, categories, mihomo)
        rules_index(providers, repository, categories, mrs_digests)
        geo_index(databases, repository)
        for directory in (databases, providers):
            directory.rename(output / directory.name)
    print(f"Built {len(categories)} categories in {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("build"))
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--repository", default=DEFAULT_REPOSITORY)
    parser.add_argument("--geo", default="geo")
    parser.add_argument("--mihomo", default="mihomo")
    args = parser.parse_args()
    build(args.output, args.config, args.repository, args.geo, args.mihomo)


if __name__ == "__main__":
    main()
