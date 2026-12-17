"""Interfejs wiersza poleceń: logstat PLIK [--threshold N] [--json]."""

from __future__ import annotations

import argparse
import json
import sys

from logstat import __version__
from logstat.parser import failed_by_ip, suspicious


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="logstat", description=__doc__)
    ap.add_argument("logfile", help="ścieżka do auth.log albo '-' dla stdin")
    ap.add_argument("-t", "--threshold", type=int, default=5)
    ap.add_argument("--json", action="store_true", help="wynik w JSON")
    ap.add_argument("--version", action="version", version=__version__)
    args = ap.parse_args(argv)

    if args.logfile == "-":
        counts = failed_by_ip(sys.stdin)
    else:
        with open(args.logfile, encoding="utf-8", errors="replace") as fh:
            counts = failed_by_ip(fh)

    hits = suspicious(counts, args.threshold)
    if args.json:
        print(json.dumps([{"ip": ip, "failed": n} for ip, n in hits]))
    else:
        for ip, n in hits:
            print(f"{ip}\t{n}")
    # kod wyjścia 1 = znaleziono podejrzane IP (przydatne jako bramka w skryptach)
    return 1 if hits else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
