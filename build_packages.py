#!/usr/bin/env python3
"""Build the TOS 7 Docker package for Linkding (dual-arch).

Generalizes the File Browser packaging (work/terramaster/build_package.py):
each app is one entry in APPS, with sources under src/<key>/:
  docker-compose.yml  - template; __APP_ID__ marks the id-bearing spots
                        (service name, container name, data paths). The
                        upstream image reference is never tokenized.
  <key>.lang          - 26-language file; __PUBLISHER__ filled at build time
  <key>.svg           - original icon artwork drawn for these packages

Produces, per app and platform (x86_64 / aarch64):
  dist/<key>/<platform>/<appid>.tar.gz        - exactly 4 files at root
  dist/<key>/<platform>/<appid>.tar.gz.sha256 - checksum (guide ch.15)
  dist/<key>/<platform>/unpacked/             - same 4 files, for -c checks

The only per-platform difference is config.ini's "platform" field; both
upstream images are multi-arch (linux/amd64 + linux/arm64).

Usage:
  python3 build_packages.py [--publisher "Developer Name"] [--app KEY]
The publisher MUST match the developer name registered on
https://developer.terra-master.com (guide ch.15 step 1).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
DIST = HERE / "dist"
PLATFORMS = ("x86_64", "aarch64")

APPS = {
    "linkding": {
        "app_id": "linkding-fe2131art",
        "version": "1.47.0",
        "host_port": 18087,
        "help": "https://linkding.link/installation/",
        "official": "https://linkding.link/",
    },
}


def config_ini(spec: dict, publisher: str, platform: str) -> str:
    app_id = spec["app_id"]
    cfg = {
        "id": app_id,
        "icon": f"/images/icons/{app_id}.svg",
        "publisher": publisher,
        "path": "http://${ip}:%d" % spec["host_port"],
        "exec": True,
        "open_path": True,
        "resize": True,
        "maxmin": True,
        "width": 0,
        "height": 0,
        "help": spec["help"],
        "version": spec["version"],
        "beta": False,
        "low_version": "TOS7.0",
        "category": ["Utilities"],
        "depend": ["DockerEngine"],
        "relation": ["docker", "DockerEngine"],
        "platform": platform,
        "official": spec["official"],
        "application_type": "docker",
        "system_id": "",
        "package": "",
        "compose_project": app_id,
        "user": app_id,
        "allow_open_in_mobile": False,
    }
    return json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"


def build(key: str, spec: dict, publisher: str) -> None:
    app_id = spec["app_id"]
    src = SRC / key
    lang_text = (src / f"{key}.lang").read_text(encoding="utf-8")
    lang_text = lang_text.replace("__PUBLISHER__", publisher)
    assert "__PUBLISHER__" not in lang_text
    compose_template = (src / "docker-compose.yml").read_text(encoding="utf-8")
    compose_text = compose_template.replace("__APP_ID__", app_id)
    assert "__APP_ID__" not in compose_text
    icon_text = (src / f"{key}.svg").read_text(encoding="utf-8")

    for platform in PLATFORMS:
        stage = DIST / key / platform / "unpacked"
        if stage.parent.exists():
            shutil.rmtree(stage.parent)
        stage.mkdir(parents=True)

        files = {
            "config.ini": config_ini(spec, publisher, platform),
            f"{app_id}.lang": lang_text,
            f"{app_id}.svg": icon_text,
            "docker-compose.yml": compose_text,
        }
        for name, text in files.items():
            with open(stage / name, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)

        tar_path = DIST / key / platform / f"{app_id}.tar.gz"
        with tarfile.open(tar_path, "w:gz") as tar:
            for name in files:
                tar.add(stage / name, arcname=name)
        digest = hashlib.sha256(tar_path.read_bytes()).hexdigest()
        (DIST / key / platform / f"{app_id}.tar.gz.sha256").write_text(
            f"{digest}  {app_id}.tar.gz\n", encoding="utf-8")
        print(f"{key} {platform}: {tar_path}  sha256={digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--publisher", default="fe2131-art",
                        help="developer name as registered on the TOS "
                             "Developer Platform")
    parser.add_argument("--app", choices=sorted(APPS), default=None,
                        help="build only this app (default: all)")
    args = parser.parse_args()
    for key, spec in APPS.items():
        if args.app is None or args.app == key:
            build(key, spec, args.publisher)
