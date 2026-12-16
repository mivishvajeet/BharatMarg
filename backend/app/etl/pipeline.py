import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.models import (
    DataSource,
    ImportError,
    ImportJob,
    PlaceReconciliation,
    SourceFile,
    SourceRecord,
)


PIPELINE_VERSION = "1.0.0"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(payload: Any) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class IngestionContext:
    """
    Idempotent, versioned, auditable ingestion helper.
    Tracks source files, record hashes, import jobs, errors, and place reconciliation.
    """

    def __init__(self, db: Session, source: DataSource, file_path: Path | None = None):
        self.db = db
        self.source = source
        self.source_file: SourceFile | None = None

        if file_path is not None and file_path.exists():
            raw = file_path.read_bytes()
            file_hash = sha256_bytes(raw)
            existing_file = (
                db.query(SourceFile)
                .filter(SourceFile.source_id == source.id, SourceFile.file_hash_sha256 == file_hash)
                .first()
            )
            if existing_file:
                self.source_file = existing_file
            else:
                self.source_file = SourceFile(
                    source_id=source.id,
                    filename=file_path.name,
                    file_hash_sha256=file_hash,
                    file_size_bytes=len(raw),
                    storage_path=str(file_path),
                )
                db.add(self.source_file)
                db.flush()

        self.job = ImportJob(
            source_id=source.id,
            source_file_id=self.source_file.id if self.source_file else None,
            pipeline_version=PIPELINE_VERSION,
            status="running",
            records_processed=0,
            records_new=0,
            records_updated=0,
            records_unchanged=0,
            records_rejected=0,
            records_unmatched=0,
        )
        db.add(self.job)
        db.flush()

    def upsert_source_record(self, external_id: str, payload: dict[str, Any]) -> tuple[SourceRecord, str]:
        """
        Returns (SourceRecord, status) where status is 'new', 'updated', or 'unchanged'.
        """
        self.job.records_processed += 1
        rec_hash = sha256_json(payload)
        existing = (
            self.db.query(SourceRecord)
            .filter(SourceRecord.source_id == self.source.id, SourceRecord.external_id == external_id)
            .first()
        )
        if existing is None:
            rec = SourceRecord(
                source_id=self.source.id,
                source_file_id=self.source_file.id if self.source_file else None,
                external_id=external_id,
                raw_payload_json=json.dumps(payload, ensure_ascii=False, default=str),
                record_hash=rec_hash,
            )
            self.db.add(rec)
            self.db.flush()
            self.job.records_new += 1
            return rec, "new"

        if existing.record_hash == rec_hash:
            self.job.records_unchanged += 1
            return existing, "unchanged"

        existing.raw_payload_json = json.dumps(payload, ensure_ascii=False, default=str)
        existing.record_hash = rec_hash
        existing.source_file_id = self.source_file.id if self.source_file else existing.source_file_id
        self.db.flush()
        self.job.records_updated += 1
        return existing, "updated"

    def log_error(
        self,
        error_code: str,
        error_message: str,
        row_number: int | None = None,
        external_id: str | None = None,
        raw_data: dict[str, Any] | None = None,
    ) -> None:
        self.job.records_rejected += 1
        err = ImportError(
            import_job_id=self.job.id,
            row_number=row_number,
            external_id=external_id,
            error_code=error_code,
            error_message=error_message,
            raw_data_json=json.dumps(raw_data, ensure_ascii=False, default=str) if raw_data else None,
        )
        self.db.add(err)

    def log_reconciliation(
        self,
        external_id: str,
        raw_place_name: str,
        raw_parent_name: str | None = None,
        raw_state_name: str | None = None,
        match_status: str = "unmatched",
        candidate_entity_type: str | None = None,
        candidate_entity_id: int | None = None,
        confidence_score: float | None = None,
        notes: str | None = None,
    ) -> None:
        self.job.records_unmatched += 1
        rec = PlaceReconciliation(
            import_job_id=self.job.id,
            source_id=self.source.id,
            external_id=external_id,
            raw_place_name=raw_place_name,
            raw_parent_name=raw_parent_name,
            raw_state_name=raw_state_name,
            candidate_entity_type=candidate_entity_type,
            candidate_entity_id=candidate_entity_id,
            match_status=match_status,
            confidence_score=confidence_score,
            resolution_notes=notes,
        )
        self.db.add(rec)

    def complete(self, report_dir: Path | None = None) -> dict[str, Any]:
        self.job.status = "completed"
        self.job.completed_at = datetime.now(timezone.utc)
        summary = {
            "import_job_id": self.job.id,
            "source_code": self.source.source_code,
            "pipeline_version": self.job.pipeline_version,
            "status": self.job.status,
            "records_processed": self.job.records_processed,
            "records_new": self.job.records_new,
            "records_updated": self.job.records_updated,
            "records_unchanged": self.job.records_unchanged,
            "records_rejected": self.job.records_rejected,
            "records_unmatched": self.job.records_unmatched,
            "completed_at": self.job.completed_at.isoformat(),
        }
        self.job.summary_json = json.dumps(summary)
        self.db.commit()

        if report_dir is not None:
            report_dir.mkdir(parents=True, exist_ok=True)
            report_file = report_dir / f"import_{self.source.source_code}_{self.job.id}.json"
            report_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")

        return summary
