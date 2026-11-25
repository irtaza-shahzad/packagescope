"""``packagescope list`` (CLI-SPEC ``list``)."""

from __future__ import annotations

import json
from pathlib import Path

from packagescope import cli
from packagescope.catalog import load_catalog
from packagescope.prep.build_targets import build_controlled


def test_list_shows_every_catalog_version_with_scenario(tmp_repo: Path, capsys):
    """T-P3-19"""
    assert cli.main(["--repo-root", str(tmp_repo), "list"]) == cli.EXIT_OK
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].split() == ["PACKAGE", "VERSION", "KIND", "SCENARIO", "TARBALL", "ADVISORY"]
    rows = [line.split() for line in lines[1:]]
    assert [(r[0], r[1], r[3]) for r in rows] == [
        ("datefmt-demo", "1.0.0", "S1"),
        ("datefmt-demo", "1.1.0", "S2"),
        ("datefmt-demo", "1.2.0", "S3"),
        ("datefmt-demo", "1.3.0", "S4"),
    ]
    assert all(r[4] == "no" for r in rows)
    assert all(line.endswith("not published") for line in lines[1:])


def test_list_reports_tarballs_and_advisory_states(tmp_repo: Path, capsys):
    """T-P3-19"""
    build_controlled(tmp_repo, load_catalog(tmp_repo))
    catalog_file = tmp_repo / "targets" / "catalog.json"
    data = json.loads(catalog_file.read_text(encoding="utf-8"))
    data["packages"].append(
        {
            "name": "lodash",
            "kind": "real",
            "registry": True,
            "versions": {
                "4.17.20": {
                    "tarball": "targets/vendor/lodash-4.17.20.tgz",
                    "advisory": "targets/advisories/lodash@4.17.20.json",
                },
                "4.17.21": {
                    "tarball": "targets/vendor/lodash-4.17.21.tgz",
                    "advisory": "targets/advisories/lodash@4.17.21.json",
                },
            },
        }
    )
    catalog_file.write_text(json.dumps(data), encoding="utf-8")
    advisories = tmp_repo / "targets" / "advisories"
    advisories.mkdir()
    (advisories / "lodash@4.17.20.json").write_text("{}", encoding="utf-8")

    assert cli.main(["--repo-root", str(tmp_repo), "list"]) == cli.EXIT_OK
    out = capsys.readouterr().out
    assert out.isascii()
    rows = {tuple(line.split()[:2]): line for line in out.splitlines()[1:]}
    assert rows[("datefmt-demo", "1.0.0")].split()[4] == "yes"
    lodash_old = rows[("lodash", "4.17.20")].split()
    assert lodash_old[2:] == ["real", "-", "no", "recorded"]
    assert rows[("lodash", "4.17.21")].endswith("not recorded")
