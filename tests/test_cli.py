import json
from pathlib import Path

from logstat.cli import main

SAMPLE = Path(__file__).parent.parent / "sample" / "auth.log"


def test_cli_text_output(capsys):
    rc = main([str(SAMPLE), "--threshold", "3"])
    out = capsys.readouterr().out.strip().splitlines()
    assert rc == 1
    assert out[0] == "203.0.113.7\t4"


def test_cli_json_output(capsys):
    main([str(SAMPLE), "-t", "3", "--json"])
    data = json.loads(capsys.readouterr().out)
    assert data == [{"ip": "203.0.113.7", "failed": 4}, {"ip": "198.51.100.23", "failed": 3}]


def test_cli_clean_log_returns_zero(capsys):
    assert main([str(SAMPLE), "--threshold", "100"]) == 0
