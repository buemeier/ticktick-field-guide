#!/usr/bin/env python3
# filename_hint: src/ticktick_field_guide/cli.py

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config_loader import load_app_config, override_config
from .io_utils import ensure_dir
from .live_experiments import run_live_create_experiment, run_live_field_scan, run_live_probe


def add_config_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Optional YAML config. Defaults to config/config.yaml or config/config.example.yaml",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="TickTick Field Guide")
    sub = parser.add_subparsers(dest="command", required=True)

    probe_parser = sub.add_parser("live-probe", help="🛰️ Read projects and lists through the TickTick Open API")
    add_config_argument(probe_parser)
    probe_parser.add_argument("--output-dir", type=Path, default=None, help="Optional output directory override")

    create_parser = sub.add_parser(
        "live-create-experiment",
        help="🧪 Create a small set of labeled test tasks in the allowed test list",
    )
    add_config_argument(create_parser)
    create_parser.add_argument("--output-dir", type=Path, default=None, help="Optional output directory override")

    scan_parser = sub.add_parser(
        "live-field-scan",
        help="🔬 Test unclear create fields and record accepted/coerced/ignored outcomes",
    )
    add_config_argument(scan_parser)
    scan_parser.add_argument("--output-dir", type=Path, default=None, help="Optional output directory override")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        config = load_app_config(getattr(args, "config", None))
        config = override_config(config, output_dir=getattr(args, "output_dir", None))
        ensure_dir(config.output_dir)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    try:
        if args.command == "live-probe":
            json_path, markdown_path = run_live_probe(config.output_dir, config_dir=config.config_path.parent)
            print(f"OK: wrote live probe to {json_path} and {markdown_path}")
            return 0

        if args.command == "live-create-experiment":
            json_path, markdown_path = run_live_create_experiment(
                config.output_dir,
                config_dir=config.config_path.parent,
            )
            print(f"OK: wrote create experiment to {json_path} and {markdown_path}")
            return 0

        if args.command == "live-field-scan":
            json_path, markdown_path = run_live_field_scan(config.output_dir, config_dir=config.config_path.parent)
            print(f"OK: wrote field scan to {json_path} and {markdown_path}")
            return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
