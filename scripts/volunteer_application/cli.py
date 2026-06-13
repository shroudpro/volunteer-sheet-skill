from __future__ import annotations

import argparse
from pathlib import Path

from .json_io import write_json
from .merge import load_research_inputs
from .paths import OUTPUT_DIR, WORK_DIR, ensure_dirs
from .profile_io import extract_profile, init_profile_template
from .report import build_workbook, validate_workbook


PROFILE_XLSX = Path("input/profile.xlsx")
OUTPUT_XLSX = OUTPUT_DIR / "志愿填报冲稳保推荐表.xlsx"


def cmd_init_profile(args: argparse.Namespace) -> None:
    ensure_dirs()
    path = Path(args.output) if args.output else PROFILE_XLSX
    init_profile_template(path)
    print(f"profile template created: {path}")


def cmd_extract_profile(args: argparse.Namespace) -> None:
    ensure_dirs()
    profile = extract_profile(Path(args.input))
    write_json(WORK_DIR / "student_profile.json", profile.model_dump())
    print(f"profile extracted: {WORK_DIR / 'student_profile.json'}")


def cmd_merge_research(_: argparse.Namespace) -> None:
    ensure_dirs()
    dataset = load_research_inputs(WORK_DIR)
    write_json(WORK_DIR / "research_dataset.json", dataset.model_dump())
    print(f"research merged: {WORK_DIR / 'research_dataset.json'}")


def cmd_rank(_: argparse.Namespace) -> None:
    ensure_dirs()
    dataset = load_research_inputs(WORK_DIR)
    write_json(WORK_DIR / "recommendations.json", [item.model_dump() for item in dataset.recommendations])
    print(f"recommendations ranked: {WORK_DIR / 'recommendations.json'}")


def cmd_build_xlsx(args: argparse.Namespace) -> None:
    ensure_dirs()
    dataset = load_research_inputs(WORK_DIR)
    output = Path(args.output) if args.output else OUTPUT_XLSX
    build_workbook(dataset, output)
    print(f"workbook created: {output}")


def cmd_validate(args: argparse.Namespace) -> None:
    output = Path(args.output) if args.output else OUTPUT_XLSX
    errors = validate_workbook(output)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print(f"validation passed: {output}")


def cmd_run(args: argparse.Namespace) -> None:
    if args.input:
        cmd_extract_profile(args)
    cmd_merge_research(args)
    cmd_rank(args)
    cmd_build_xlsx(args)
    cmd_validate(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="volunteer_application")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init-profile")
    init.add_argument("--output", default="")
    init.set_defaults(func=cmd_init_profile)
    extract = sub.add_parser("extract-profile")
    extract.add_argument("--input", required=True)
    extract.set_defaults(func=cmd_extract_profile)
    merge = sub.add_parser("merge-research")
    merge.set_defaults(func=cmd_merge_research)
    rank = sub.add_parser("rank")
    rank.set_defaults(func=cmd_rank)
    build = sub.add_parser("build-xlsx")
    build.add_argument("--output", default="")
    build.set_defaults(func=cmd_build_xlsx)
    validate = sub.add_parser("validate")
    validate.add_argument("--output", default="")
    validate.set_defaults(func=cmd_validate)
    run = sub.add_parser("run")
    run.add_argument("--input", default="")
    run.add_argument("--output", default="")
    run.set_defaults(func=cmd_run)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
