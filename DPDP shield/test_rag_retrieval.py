import json
import unittest
from pathlib import Path

from ask_dpdp import get_neighboring_context
from search_chunks import search_chunks


project_folder = Path(__file__).resolve().parent
chunks_path = project_folder / "documents" / "dpdp_chunks.json"


class TestRagRetrieval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not chunks_path.exists():
            raise FileNotFoundError(
                f"Chunks file not found: {chunks_path}. "
                "Run create_chunks.py first."
            )

        with chunks_path.open("r", encoding="utf-8") as file:
            cls.chunks = json.load(file)

    def test_delete_question_finds_erasure_passage(self):
        results = search_chunks(
            "How can I delete my personal information?",
            self.chunks
        )

        self.assertTrue(results, "Search returned no results.")

        top_chunk = results[0][1]
        self.assertEqual(top_chunk["chunk_id"], "page_10_chunk_2")

    def test_top_match_includes_previous_chunk_as_context(self):
        results = search_chunks(
            "How can I delete my personal information?",
            self.chunks
        )

        self.assertTrue(results, "Search returned no results.")

        top_chunk = results[0][1]
        context = get_neighboring_context(top_chunk, self.chunks)
        context_ids = [chunk["chunk_id"] for chunk in context]

        self.assertIn("page_10_chunk_1", context_ids)
        self.assertIn("page_10_chunk_2", context_ids)

    def test_bicycle_question_has_no_keyword_match(self):
        results = search_chunks(
            "What does the Act say about repairing bicycles?",
            self.chunks
        )

        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)