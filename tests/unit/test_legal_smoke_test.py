import json
from pathlib import Path
import tempfile

from ingestion.legal_smoke_test import run_legal_smoke_test


def test_legal_smoke_test_processes_preview_documents_into_pending_candidates():
    payload = {
        "imported_sources": [
            {
                "documents": [
                    {
                        "source_id": "AufenthG:§ 1",
                        "source_type": "law",
                        "title": "§ 1 Zweck",
                        "jurisdiction": "DE",
                        "language": "de",
                        "source_uri_or_ref": "data/legal_xml/AufenthG.xml",
                        "body_text": "Das Gesetz dient der Steuerung des Zuzugs von Ausländern.",
                    },
                    {
                        "source_id": "AufenthG:§ 2",
                        "source_type": "law",
                        "title": "§ 2 Begriffsbestimmungen",
                        "jurisdiction": "DE",
                        "language": "de",
                        "source_uri_or_ref": "data/legal_xml/AufenthG.xml",
                        "body_text": "Ausländer ist jeder, der nicht Deutscher ist.",
                    },
                ]
            }
        ]
    }
    with tempfile.TemporaryDirectory() as tmpdir:
        preview = Path(tmpdir) / "preview.json"
        preview.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        result = run_legal_smoke_test(str(preview))
    assert result["processed_documents"] == 2
    assert result["candidate_entity_count"] == 2
    assert result["candidate_claim_count"] == 2
    assert result["sampled_claims"][0]["review_state"] == "pending"
