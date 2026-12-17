"""Parsowanie linii z auth.log (format sshd/syslog)."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

_FAILED = re.compile(
    r"sshd\[\d+\]: Failed (?:password|publickey) for (?:invalid user )?"
    r"(?P<user>\S+) from (?P<ip>\d{1,3}(?:\.\d{1,3}){3}) port \d+"
)
_ACCEPTED = re.compile(
    r"sshd\[\d+\]: Accepted (?:password|publickey) for "
    r"(?P<user>\S+) from (?P<ip>\d{1,3}(?:\.\d{1,3}){3}) port \d+"
)


@dataclass(frozen=True)
class Event:
    kind: str  # "failed" albo "accepted"
    user: str
    ip: str


def parse_line(line: str) -> Event | None:
    """Zwraca zdarzenie SSH albo None, jeśli linia nie dotyczy logowania."""
    if m := _FAILED.search(line):
        return Event("failed", m["user"], m["ip"])
    if m := _ACCEPTED.search(line):
        return Event("accepted", m["user"], m["ip"])
    return None


def failed_by_ip(lines: Iterable[str]) -> Counter[str]:
    """Liczy nieudane próby logowania dla każdego adresu IP."""
    counts: Counter[str] = Counter()
    for line in lines:
        event = parse_line(line)
        if event is not None and event.kind == "failed":
            counts[event.ip] += 1
    return counts


def suspicious(counts: Counter[str], threshold: int) -> list[tuple[str, int]]:
    """Adresy z liczbą nieudanych prób >= threshold, malejąco."""
    if threshold < 1:
        raise ValueError("threshold musi być >= 1")
    hits = [(ip, n) for ip, n in counts.items() if n >= threshold]
    return sorted(hits, key=lambda item: (-item[1], item[0]))
