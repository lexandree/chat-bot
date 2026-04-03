from pathlib import Path
import shutil
import tempfile

from ingestion.legal_xml_import import build_legal_import_corpus, load_import_manifest, parse_legal_xml


def test_parse_legal_xml_extracts_substantive_sections_from_aufenthg():
    with tempfile.TemporaryDirectory() as tmpdir:
        target = Path(tmpdir) / "AufenthG.xml"
        shutil.copyfile("AufenthG.top.xml", target)
        parsed = parse_legal_xml(str(target), law_code="AufenthG")
        assert parsed["document_count"] >= 5
        first = parsed["documents"][0]
        assert first["law_code"] == "AufenthG"
        assert first["source_type"] == "law"
        assert first["section_ref"].startswith("§")
        assert first["body_text"]


def test_build_legal_import_corpus_reports_missing_laws_but_imports_present_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        data_root = Path(tmpdir) / "data" / "legal_xml"
        data_root.mkdir(parents=True)
        shutil.copyfile("AufenthG.top.xml", data_root / "AufenthG.xml")
        manifest = load_import_manifest("tests/fixtures/legal_xml_import_manifest.json")
        for item in manifest["inputs"]:
            item["path"] = str(Path(tmpdir) / item["path"])
        corpus = build_legal_import_corpus(manifest)
        assert corpus["imported_source_count"] == 1
        assert corpus["imported_document_count"] >= 5
        assert {item["law_code"] for item in corpus["missing_inputs"]} == {"AsylG", "BeschV"}
