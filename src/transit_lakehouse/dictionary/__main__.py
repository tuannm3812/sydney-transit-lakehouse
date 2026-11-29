"""Write or check docs/14_data_dictionary.md.

    python -m transit_lakehouse.dictionary          # regenerate
    python -m transit_lakehouse.dictionary --check  # exit 1 if stale

Needs the ``gold`` extras (dbt's PyYAML, DuckDB and PyIceberg).
"""

from __future__ import annotations

import argparse
import sys

from transit_lakehouse.dictionary.build import (
    DOC,
    all_tables,
    missing_descriptions,
    render,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 if a column has no description or the file is stale",
    )
    args = parser.parse_args(argv)
    missing = missing_descriptions(all_tables())
    if missing:
        print("columns with no description:", *missing, sep="\n  ")
        return 1
    text = render()
    if args.check:
        current = DOC.read_text() if DOC.exists() else ""
        if current != text:
            print(
                f"{DOC.name} is stale: run python -m "
                "transit_lakehouse.dictionary"
            )
            return 1
        return 0
    DOC.write_text(text)
    print(f"wrote {DOC}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
