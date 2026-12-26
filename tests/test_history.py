"""Tests for the Chat History + Learned-items features (26 Dec 2026).

Run with: python -m unittest discover -s tests -v

History and learned-item tests use a temporary SQLite file, never
the real data/kamal.db. Flask route tests point the app's memory
module at a temp DB for the duration of each test.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from kamal import memory
from kamal.brain import ask
import app as kamal_app


class TestHistoryMemory(unittest.TestCase):
    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        memory.init_db(self.db)

    def tearDown(self):
        os.unlink(self.db)

    def test_ask_logs_conversation(self):
        ask("python kya hai", db_path=self.db, allow_web=False)
        history = memory.get_conversations(db_path=self.db)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["user_message"], "python kya hai")
        self.assertIn("Python", history[0]["reply"])
        self.assertIn("id", history[0])
        self.assertIn("created_at", history[0])

    def test_history_newest_first_and_limit(self):
        for q in ("python kya hai", "flask kya hai", "varanasi kahan hai"):
            ask(q, db_path=self.db, allow_web=False)
        history = memory.get_conversations(limit=2, db_path=self.db)
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["user_message"], "varanasi kahan hai")

    def test_delete_one_conversation(self):
        ask("python kya hai", db_path=self.db, allow_web=False)
        ask("flask kya hai", db_path=self.db, allow_web=False)
        first = memory.get_conversations(db_path=self.db)[0]
        self.assertTrue(memory.delete_conversation(first["id"], db_path=self.db))
        self.assertEqual(len(memory.get_conversations(db_path=self.db)), 1)
        # Deleting a missing id returns False.
        self.assertFalse(memory.delete_conversation(99999, db_path=self.db))

    def test_clear_conversations(self):
        ask("python kya hai", db_path=self.db, allow_web=False)
        removed = memory.clear_conversations(db_path=self.db)
        self.assertEqual(removed, 1)
        self.assertEqual(memory.get_conversations(db_path=self.db), [])


class TestLearnedItems(unittest.TestCase):
    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        memory.init_db(self.db)

    def tearDown(self):
        os.unlink(self.db)

    def test_taught_item_listed_but_seed_not(self):
        ask(
            "seekho: meri pasand ka rang ka jawab neela hai",
            db_path=self.db,
            allow_web=False,
        )
        learned = memory.get_taught_qa(db_path=self.db)
        self.assertEqual(len(learned), 1)
        self.assertEqual(learned[0]["question"], "meri pasand ka rang")
        self.assertEqual(learned[0]["source"], "taught")
        # No seed pair is ever in the learned list.
        self.assertTrue(all(item["source"] != "seed" for item in learned))

    def test_delete_taught_item(self):
        ask(
            "seekho: meri pasand ka rang ka jawab neela hai",
            db_path=self.db,
            allow_web=False,
        )
        item = memory.get_taught_qa(db_path=self.db)[0]
        self.assertTrue(memory.delete_qa(item["id"], db_path=self.db))
        self.assertEqual(memory.get_taught_qa(db_path=self.db), [])
        # After deleting, Kamal no longer recalls it (fallback, no web).
        result = ask("meri pasand ka rang kya hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "fallback")

    def test_seed_pair_cannot_be_deleted(self):
        all_qa = memory.get_all_qa(db_path=self.db)
        seed = [p for p in all_qa if p["source"] == "seed"][0]
        self.assertFalse(memory.delete_qa(seed["id"], db_path=self.db))
        self.assertGreaterEqual(memory.count_qa(self.db), 20)


class TestHistoryRoutes(unittest.TestCase):
    """Flask endpoints, pointed at a temp DB."""

    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self._real_db_path = memory.DB_PATH
        memory.DB_PATH = Path(self.db)
        memory.init_db(self.db)
        ask("python kya hai", db_path=self.db, allow_web=False)
        ask(
            "seekho: meri pasand ka rang ka jawab neela hai",
            db_path=self.db,
            allow_web=False,
        )
        self.client = kamal_app.app.test_client()

    def tearDown(self):
        memory.DB_PATH = self._real_db_path
        os.unlink(self.db)

    def test_get_history(self):
        res = self.client.get("/api/history")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(len(data["history"]), 2)
        self.assertEqual(data["history"][0]["user_message"],
                         "seekho: meri pasand ka rang ka jawab neela hai")

    def test_delete_history_one_and_all(self):
        entry_id = self.client.get("/api/history").get_json()["history"][0]["id"]
        res = self.client.delete(f"/api/history/{entry_id}")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(self.client.get("/api/history").get_json()["history"]), 1)
        res = self.client.delete("/api/history")
        self.assertEqual(res.get_json()["deleted"], 1)
        self.assertEqual(self.client.get("/api/history").get_json()["history"], [])
        # Missing entry -> 404.
        self.assertEqual(self.client.delete("/api/history/99999").status_code, 404)

    def test_history_export_is_json_download(self):
        res = self.client.get("/api/history/export")
        self.assertEqual(res.status_code, 200)
        self.assertIn("attachment", res.headers.get("Content-Disposition", ""))
        data = json.loads(res.data.decode("utf-8"))
        self.assertEqual(len(data["history"]), 2)

    def test_learned_page_and_api(self):
        res = self.client.get("/seekha")
        self.assertEqual(res.status_code, 200)
        self.assertIn("meri pasand ka rang", res.data.decode("utf-8"))
        res = self.client.get("/api/learned")
        learned = res.get_json()["learned"]
        self.assertEqual(len(learned), 1)
        # Delete it via the API.
        res = self.client.delete(f"/api/learned/{learned[0]['id']}")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self.client.get("/api/learned").get_json()["learned"], [])

    def test_learned_delete_seed_is_refused(self):
        seed = [p for p in memory.get_all_qa(db_path=self.db)
                if p["source"] == "seed"][0]
        res = self.client.delete(f"/api/learned/{seed['id']}")
        self.assertEqual(res.status_code, 404)
        self.assertGreaterEqual(memory.count_qa(self.db), 20)


if __name__ == "__main__":
    unittest.main()
