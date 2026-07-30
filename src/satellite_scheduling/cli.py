import argparse
from pathlib import Path

from satellite_scheduling.solver import run_case


def build_parser():
    parser = argparse.ArgumentParser(description="Solve a satellite scheduling MILP case.")
    parser.add_argument("--input-dir", required=True, type=Path, help="Directory containing activity/contact CSV inputs.")
    parser.add_argument("--case-id", required=True, type=int, help="Case id suffix used in input and output filenames.")
    parser.add_argument("--output-dir", required=True, type=Path, help="Directory where the result CSV will be written.")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    run_case(args.input_dir, args.case_id, args.output_dir)


if __name__ == "__main__":
    main()
