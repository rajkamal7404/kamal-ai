"""Real tests for Kamal AI - run with: python -m unittest discover -s tests -v

These use a temporary SQLite file, never the real data/kamal.db.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from kamal import memory
from kamal.brain import ask, best_match
from kamal.config import FALLBACK_MESSAGE
from kamal.teacher import parse_teach


class TestTeacher(unittest.TestCase):
    def test_parse_teach_hindi(self):
        q, a = parse_teach(
            "seekho: varanasi kahan hai ka jawab Varanasi Uttar Pradesh mein hai"
        )
        self.assertEqual(q, "varanasi kahan hai")
        self.assertEqual(a, "Varanasi Uttar Pradesh mein hai")

    def test_parse_teach_not_a_command(self):
        self.assertIsNone(parse_teach("python kya hai"))
        self.assertIsNone(parse_teach("seekho kuch bhi"))


class TestBrain(unittest.TestCase):
    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        memory.init_db(self.db)

    def tearDown(self):
        os.unlink(self.db)

    def test_seed_data_loaded(self):
        # Seed file has 30 pairs; at least 20 must load.
        self.assertGreaterEqual(memory.count_qa(self.db), 20)

    def test_exact_seed_answer(self):
        result = ask("python kya hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "memory")
        self.assertIn("Python", result["reply"])

    def test_learn_then_recall(self):
        # Teach a brand-new fact, then ask it again - Kamal must recall it.
        taught = ask(
            "seekho: kamal ka favourite rang ka jawab Kamal ka favourite rang gulabi hai",
            db_path=self.db,
            allow_web=False,
        )
        self.assertEqual(taught["source"], "taught")
        recalled = ask("kamal ka favourite rang kya hai", db_path=self.db, allow_web=False)
        self.assertEqual(recalled["source"], "memory")
        self.assertIn("gulabi", recalled["reply"].lower())

    def test_fallback_is_exact_hindi_message(self):
        result = ask(
            "zxqv wobble flibberty gibberish question",
            db_path=self.db,
            allow_web=False,
        )
        self.assertEqual(result["source"], "fallback")
        self.assertEqual(result["reply"], FALLBACK_MESSAGE)
        self.assertIn("abhi main seekh raha hoon", result["reply"])

    def test_best_match_scores_similar_question(self):
        pairs = memory.get_all_qa(db_path=self.db)
        matched = best_match("python kya hota hai", pairs)
        self.assertIsNotNone(matched)
        answer, score, _src = matched
        self.assertGreaterEqual(score, 0.25)
        self.assertIn("Python", answer)


if __name__ == "__main__":
    unittest.main()
