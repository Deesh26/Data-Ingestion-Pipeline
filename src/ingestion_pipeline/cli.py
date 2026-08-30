import argparse
import json
from pathlib import Path

from .config import PipelineConfig
from .pipeline import IngestionPipeline
from .sources import read_api, read_csv, read_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the local ingestion pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--type", choices=("csv", "json", "api"), required=True)
    run_parser.add_argument("--source", required=True, help="File path or API URL")
    run_parser.add_argument("--name", required=True, help="Short source name stored with records")
    run_parser.add_argument("--items-key", default=None)

    subparsers.add_parser("stats")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    root = Path.cwd()
    config = PipelineConfig.local(root)
    pipeline = IngestionPipeline(
        config.database_path,
        config.quarantine_path,
        config.log_path,
    )

    try:
        if args.command == "run":
            if args.type == "csv":
                records = read_csv(Path(args.source))
            elif args.type == "json":
                records = read_json(Path(args.source))
            else:
                records = read_api(args.source, args.items_key)

            metrics = pipeline.run(records, args.name)
            print(json.dumps(metrics, indent=2))
        else:
            print(f"events loaded: {pipeline.database.event_count()}")
            for run in pipeline.database.recent_runs():
                print(json.dumps(run))
    finally:
        pipeline.close()


if __name__ == "__main__":
    main()
