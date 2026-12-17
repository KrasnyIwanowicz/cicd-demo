from collections import Counter

import pytest

from logstat.parser import Event, failed_by_ip, parse_line, suspicious

FAILED = "Dec 17 10:01:02 lab sshd[811]: Failed password for root from 203.0.113.7 port 52144 ssh2"
INVALID = (
    "Dec 17 10:01:05 lab sshd[812]: Failed password for invalid user admin "
    "from 198.51.100.23 port 40022 ssh2"
)
ACCEPTED = (
    "Dec 17 10:02:00 lab sshd[900]: Accepted publickey for madzia "
    "from 192.0.2.10 port 50500 ssh2: ED25519 SHA256:abc"
)
NOISE = "Dec 17 10:03:00 lab CRON[1000]: (root) CMD (run-parts /etc/cron.hourly)"


def test_parse_failed_password():
    assert parse_line(FAILED) == Event("failed", "root", "203.0.113.7")


def test_parse_invalid_user():
    assert parse_line(INVALID) == Event("failed", "admin", "198.51.100.23")


def test_parse_accepted():
    assert parse_line(ACCEPTED) == Event("accepted", "madzia", "192.0.2.10")


def test_noise_is_ignored():
    assert parse_line(NOISE) is None


def test_failed_by_ip_counts_only_failures():
    counts = failed_by_ip([FAILED, FAILED, INVALID, ACCEPTED, NOISE])
    assert counts == Counter({"203.0.113.7": 2, "198.51.100.23": 1})


def test_suspicious_threshold_is_inclusive():
    counts = Counter({"a": 3, "b": 2, "c": 5})
    assert suspicious(counts, 3) == [("c", 5), ("a", 3)]


def test_suspicious_rejects_bad_threshold():
    with pytest.raises(ValueError):
        suspicious(Counter(), 0)
