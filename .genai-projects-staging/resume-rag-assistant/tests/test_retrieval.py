import unittest

from resume_rag.retrieval import LocalRetriever, chunk_text


class RetrievalTests(unittest.TestCase):
    def test_chunks_overlap(self):
        chunks = chunk_text("one two three four five six", size=4, overlap=2)
        self.assertEqual(chunks[0], "one two three four")
        self.assertTrue(chunks[1].startswith("three four"))

    def test_relevant_chunk_ranks_first(self):
        retriever = LocalRetriever([
            "Built React dashboards and reusable frontend components.",
            "Developed FastAPI services with Kafka and Redis.",
        ])
        results = retriever.search("Which FastAPI backend tools were used?")
        self.assertIn("FastAPI", results[0].text)

    def test_empty_query_has_no_results(self):
        self.assertEqual(LocalRetriever(["React developer"]).search(""), [])


if __name__ == "__main__":
    unittest.main()
