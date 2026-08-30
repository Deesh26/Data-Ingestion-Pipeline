from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PipelineConfig:
    database_path: Path
    quarantine_path: Path
    log_path: Path

    @classmethod
    def local(cls, root: Path) -> "PipelineConfig":
        output = root / "output"
        output.mkdir(parents=True, exist_ok=True)
        return cls(
            database_path=output / "ingestion.db",
            quarantine_path=output / "quarantine.jsonl",
            log_path=output / "pipeline.log",
        )
