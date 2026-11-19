import unittest

from app.retrieval import Record, build_prompt, retrieve


RECORDS = [
    Record("a1", "tenant-1", "Action Items", "Renewal call", "Schedule sponsor call", "Open"),
    Record("a2", "tenant-2", "Action Items", "Renewal call", "Private record", "Open"),
    Record("o1", "tenant-1", "Objectives", "Adoption", "Increase active users", "In Progress"),
]


class RetrievalTests(unittest.TestCase):
    def test_tenant_isolation(self):
        results = retrieve(RECORDS, "tenant-1", "renewal call")
        self.assertEqual([record.record_id for record in results], ["a1"])

    def test_module_filter(self):
        results = retrieve(RECORDS, "tenant-1", "active users", "Objectives")
        self.assertEqual(results[0].record_id, "o1")

    def test_prompt_contains_source_id(self):
        prompt = build_prompt("What is open?", [RECORDS[0]])
        self.assertIn("[a1]", prompt)


if __name__ == "__main__":
    unittest.main()
