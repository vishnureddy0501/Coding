import unittest

from llm_eval.scoring import evaluate_answer


class ScoringTests(unittest.TestCase):
    def test_passing_answer(self):
        score = evaluate_answer("The renewal review is Friday.", ["Friday"], ["Monday"], 10)
        self.assertTrue(score.passed)

    def test_missing_keyword_fails(self):
        score = evaluate_answer("The meeting is scheduled.", ["Friday"])
        self.assertFalse(score.passed)
        self.assertEqual(score.missing_keywords, ["Friday"])

    def test_forbidden_phrase_fails(self):
        score = evaluate_answer("I don't know the answer.", forbidden_phrases=["I don't know"])
        self.assertFalse(score.passed)

    def test_length_limit(self):
        score = evaluate_answer("one two three four", max_words=3)
        self.assertFalse(score.within_length)


if __name__ == "__main__":
    unittest.main()
