import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from app.answer import answer_question
from app.chunking import chunk_file
from app.file_catalog import (
    find_files_by_extension,
    find_files_by_name,
    list_indexed_files,
)
from app.file_loader import load_files
from app.ingestion import ingest_path
from app.intent import (
    ANSWER,
    FILE_LOOKUP,
    LIST_FILES,
    SEMANTIC_LOCATE,
    detect_intent,
    extract_file_name,
)
from app.locator import locate_sources
from app.prompts import build_prompt
from app.query import query_collection
from app.router import handle_query
from scripts.brain import display_result


class FakePage:
    def __init__(self, text):
        self.text = text

    def extract_text(self):
        return self.text


class FakeCollection:
    def __init__(self, query_result=None, metadatas=None):
        self.query_result = query_result
        self.metadatas = metadatas or []
        self.add_calls = []

    def add(self, **kwargs):
        self.add_calls.append(kwargs)

    def query(self, **_kwargs):
        return self.query_result

    def get(self, **_kwargs):
        return {"metadatas": self.metadatas}


class PdfAndPagePipelineTests(unittest.TestCase):
    def test_pdf_loader_keeps_real_page_numbers_and_skips_blank_pages(self):
        reader = type(
            "Reader",
            (),
            {
                "pages": [
                    FakePage("first page"),
                    FakePage("  "),
                    FakePage("third page"),
                ]
            },
        )()

        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "NOTES.PDF"
            pdf_path.touch()

            with patch("app.file_loader.PdfReader", return_value=reader):
                records = load_files(str(pdf_path))

        self.assertEqual([record["page_number"] for record in records], [1, 3])
        self.assertTrue(all(record["extension"] == ".pdf" for record in records))

    def test_page_number_is_part_of_chunk_identity_and_metadata(self):
        base_file = {
            "path": "notes.pdf",
            "file_name": "notes.pdf",
            "extension": ".pdf",
            "text": "abcdefghij",
        }
        page_one = chunk_file(
            {**base_file, "page_number": 1},
            chunk_size=6,
            overlap=1,
        )
        page_two = chunk_file(
            {**base_file, "page_number": 2},
            chunk_size=6,
            overlap=1,
        )

        self.assertNotEqual(page_one[0]["id"], page_two[0]["id"])
        self.assertIn("page_1", page_one[0]["id"])
        self.assertEqual(page_two[0]["page_number"], 2)

    def test_ingestion_stores_chroma_safe_page_metadata(self):
        collection = FakeCollection()
        files = [
            {
                "path": "notes.pdf",
                "file_name": "notes.pdf",
                "extension": ".pdf",
                "text": "page text",
                "page_number": 4,
            },
            {
                "path": "note.txt",
                "file_name": "note.txt",
                "extension": ".txt",
                "text": "plain text",
                "page_number": None,
            },
        ]

        with (
            patch("app.ingestion.file_loader.load_files", return_value=files),
            patch(
                "app.ingestion.vector_store.reset_collection",
                return_value=collection,
            ),
            patch(
                "app.ingestion.embeddings.get_embedding",
                return_value=[0.1, 0.2],
            ),
        ):
            count = ingest_path(
                "unused",
                reset=True,
                chunk_size=100,
                overlap=0,
            )

        self.assertEqual(count, 2)
        self.assertEqual(
            [
                call["metadatas"][0]["page_number"]
                for call in collection.add_calls
            ],
            ["4", "None"],
        )

    def test_query_and_answer_restore_page_aware_sources(self):
        collection = FakeCollection(
            query_result={
                "documents": [["relevant text"]],
                "metadatas": [[{
                    "source_path": "notes.pdf",
                    "file_name": "notes.pdf",
                    "extension": ".pdf",
                    "page_number": "4",
                    "chunk_index": "2",
                }]],
                "distances": [[0.12]],
            }
        )

        with (
            patch("app.query.get_embedding", return_value=[0.1, 0.2]),
            patch(
                "app.query.get_or_create_collection",
                return_value=collection,
            ),
        ):
            results = query_collection("question")

        self.assertEqual(results[0]["page_number"], 4)
        self.assertEqual(results[0]["chunk_index"], 2)

        prompt = build_prompt(results, "question")
        self.assertIn("Page number: 4", prompt)
        self.assertIn("[notes.pdf, page 4, chunk 2]", prompt)

        with (
            patch("app.answer.query_collection", return_value=results),
            patch("app.answer.ask_llm", return_value="answer"),
        ):
            answer = answer_question("question")

        self.assertEqual(answer["sources"][0]["page_number"], 4)


class DiscoveryAndRoutingTests(unittest.TestCase):
    def test_locator_groups_sources_and_ranks_best_match(self):
        results = [
            {
                "source_path": "a.pdf",
                "file_name": "a.pdf",
                "extension": ".pdf",
                "page_number": 3,
                "chunk_index": 1,
                "distance": 0.4,
                "text": "less relevant",
            },
            {
                "source_path": "b.txt",
                "file_name": "b.txt",
                "extension": ".txt",
                "page_number": None,
                "chunk_index": 0,
                "distance": 0.2,
                "text": "best result",
            },
            {
                "source_path": "a.pdf",
                "file_name": "a.pdf",
                "extension": ".pdf",
                "page_number": 2,
                "chunk_index": 0,
                "distance": 0.1,
                "text": "best pdf page",
            },
        ]

        with patch("app.locator.query_collection", return_value=results):
            locations = locate_sources("where?")

        self.assertEqual(
            [location["source_path"] for location in locations],
            ["a.pdf", "b.txt"],
        )
        self.assertEqual(locations[0]["pages"], [2, 3])
        self.assertEqual(locations[0]["best_page"], 2)

    def test_catalog_lists_and_filters_without_embeddings(self):
        collection = FakeCollection(
            metadatas=[
                {
                    "source_path": "notes/final.pdf",
                    "file_name": "Final.PDF",
                    "extension": ".pdf",
                    "page_number": "2",
                    "chunk_index": "0",
                },
                {
                    "source_path": "notes/final.pdf",
                    "file_name": "Final.PDF",
                    "extension": ".pdf",
                    "page_number": "3",
                    "chunk_index": "0",
                },
                {
                    "source_path": "code/example.py",
                    "file_name": "example.py",
                    "extension": ".py",
                    "page_number": "None",
                    "chunk_index": 1,
                },
            ]
        )

        with patch(
            "app.file_catalog.get_or_create_collection",
            return_value=collection,
        ):
            files = list_indexed_files()
            named = find_files_by_name("FINAL.pdf")
            python_files = find_files_by_extension("PY")

        self.assertEqual(len(files), 2)
        self.assertEqual(named[0]["pages"], [2, 3])
        self.assertEqual(python_files[0]["file_name"], "example.py")

    def test_intent_detection_is_word_safe_and_case_insensitive(self):
        cases = {
            "What files are indexed?": LIST_FILES,
            "LIST PDFs": FILE_LOOKUP,
            "Where is REPORT.PDF?": FILE_LOOKUP,
            "Where is dynamic programming?": SEMANTIC_LOCATE,
            "What is a PDF?": ANSWER,
            "Copy files to backup": ANSWER,
        }

        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(detect_intent(query), expected)

        self.assertIsNone(extract_file_name("List .pdf files"))

    def test_router_dispatches_each_intent(self):
        with (
            patch("app.router.list_indexed_files", return_value=["all"]),
            patch("app.router.find_files_by_extension", return_value=["pdf"]),
            patch("app.router.locate_sources", return_value=["location"]),
            patch(
                "app.router.answer_question",
                return_value={"answer": "answer"},
            ),
        ):
            self.assertEqual(
                handle_query("Show all files")["data"],
                ["all"],
            )
            self.assertEqual(
                handle_query("List PDFs")["data"],
                ["pdf"],
            )
            self.assertEqual(
                handle_query("Where is the algorithm?")["data"],
                ["location"],
            )
            self.assertEqual(
                handle_query("Explain the algorithm")["data"],
                {"answer": "answer"},
            )

    def test_unified_cli_formats_page_aware_locations(self):
        result = {
            "intent": SEMANTIC_LOCATE,
            "query": "where?",
            "data": [{
                "file_name": "notes.pdf",
                "source_path": "notes.pdf",
                "extension": ".pdf",
                "pages": [2, 3],
                "chunks": [0],
                "best_page": 2,
                "best_chunk_index": 0,
                "best_distance": 0.1,
                "preview": "matching text",
            }],
        }

        output = io.StringIO()
        with redirect_stdout(output):
            display_result(result)

        rendered = output.getvalue()
        self.assertIn("Matching pages: 2, 3", rendered)
        self.assertIn("Best match: Page 2, Chunk 0", rendered)


if __name__ == "__main__":
    unittest.main()
