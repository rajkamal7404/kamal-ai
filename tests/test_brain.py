"""Real tests for Kamal AI - run with: python -m unittest discover -s tests -v

These use a temporary SQLite file, never the real data/kamal.db,
except the /api/chat length test, which only checks the 400 error
(before any answer is looked up).

Web tests never hit the real internet: they either run with
allow_web=False (expecting the Hindi fallback) or mock
kamal.websearch.search / _get_json.
"""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from kamal import memory, websearch
from kamal.brain import _tokens, ask, best_match
from kamal.config import FALLBACK_MESSAGE, SEED_PROTECTED_MESSAGE
from kamal.teacher import parse_teach

PYTHON_ANSWER_MARKER = "Python ek aasan"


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

    # --- old tests (must keep passing) ---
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

    # --- Problem 1: stopwords ---
    def test_tokens_remove_stopwords(self):
        self.assertEqual(_tokens("varanasi kahan hai"), ["varanasi"])
        self.assertEqual(_tokens("taj mahal kahan hai"), ["taj", "mahal"])
        self.assertEqual(_tokens("python kya hai"), ["python"])
        self.assertEqual(_tokens("what is python"), ["python"])

    # --- Problems 2/3/4: strict matching + offline fallback ---
    def test_python_kya_hota_hai_still_matches(self):
        result = ask("python kya hota hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "memory")
        self.assertIn(PYTHON_ANSWER_MARKER, result["reply"])

    def test_bharat_rajdhani_answer(self):
        result = ask("bharat ki rajdhani kya hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "memory")
        self.assertIn("New Delhi", result["reply"])

    def test_varanasi_offline_is_fallback_not_python(self):
        result = ask("varanasi kahan hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "fallback")
        self.assertEqual(result["reply"], FALLBACK_MESSAGE)
        self.assertNotIn(PYTHON_ANSWER_MARKER, result["reply"])

    def test_taj_mahal_offline_is_fallback_not_python(self):
        result = ask("taj mahal kahan hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "fallback")
        self.assertEqual(result["reply"], FALLBACK_MESSAGE)
        self.assertNotIn(PYTHON_ANSWER_MARKER, result["reply"])

    def test_python_creator_is_not_generic_python_answer(self):
        result = ask("python ka creator kaun hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "fallback")
        self.assertNotIn(PYTHON_ANSWER_MARKER, result["reply"])

    def test_flask_creator_is_not_generic_flask_answer(self):
        result = ask("flask ka creator kaun hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "fallback")
        self.assertNotIn("Flask Python ka ek halka", result["reply"])

    def test_pradhan_mantri_is_not_rajdhani_answer(self):
        result = ask(
            "bharat ke pradhan mantri kaun hai", db_path=self.db, allow_web=False
        )
        self.assertEqual(result["source"], "fallback")
        self.assertNotIn("New Delhi", result["reply"])
        self.assertNotIn("rajdhani", result["reply"].lower())

    def test_best_match_rejects_single_word_overlap(self):
        pairs = memory.get_all_qa(db_path=self.db)
        self.assertIsNone(best_match("python ka creator kaun hai", pairs))
        self.assertIsNone(best_match("flask ka creator kaun hai", pairs))
        self.assertIsNone(best_match("bharat ke pradhan mantri kaun hai", pairs))
        self.assertIsNotNone(best_match("python kya hota hai", pairs))

    # --- Problem 3: topic extraction + mocked web search ---
    def test_extract_topic(self):
        self.assertEqual(websearch.extract_topic("taj mahal kahan hai"), "taj mahal")
        self.assertEqual(websearch.extract_topic("varanasi kahan hai"), "varanasi")
        self.assertEqual(websearch.extract_topic("पायथन क्या है"), "python")

    def test_web_search_uses_topic_not_whole_question(self):
        seen_urls = []

        def fake_get_json(url):
            seen_urls.append(url)
            # English Wikipedia title lookup for the topic "taj mahal".
            if "page/summary/taj%20mahal" in url:
                return {"extract": "The Taj Mahal is a white marble mausoleum in Agra, India, built by Mughal emperor Shah Jahan."}
            return {}

        with mock.patch.object(websearch, "_get_json", side_effect=fake_get_json):
            with mock.patch.object(websearch, "duckduckgo_search", return_value=None):
                result = websearch.search("taj mahal kahan hai")
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "wikipedia")
        self.assertIn("Taj Mahal", result["text"])
        # No call may use the whole question as a Wikipedia title.
        self.assertFalse(any("taj%20mahal%20kahan%20hai" in u for u in seen_urls))

    def test_web_search_tries_hindi_wikipedia(self):
        def fake_get_json(url):
            if "hi.wikipedia.org" in url and "page/summary" in url:
                return {"extract": "वाराणसी भारत के उत्तर प्रदेश राज्य का एक प्रसिद्ध शहर है जो गंगा नदी के किनारे बसा है।"}
            return {}

        with mock.patch.object(websearch, "_get_json", side_effect=fake_get_json):
            with mock.patch.object(websearch, "duckduckgo_search", return_value=None):
                result = websearch.search("varanasi kahan hai")
        self.assertIsNotNone(result)
        self.assertEqual(result["source"], "wikipedia")
        self.assertIn("वाराणसी", result["text"])

    # --- Problem 4: web answers are remembered ---
    def test_web_answer_is_saved_and_recalled_from_memory(self):
        wiki_text = "Varanasi is a city in Uttar Pradesh, India, on the banks of the Ganges river."
        with mock.patch.object(
            websearch, "search", return_value={"text": wiki_text, "source": "wikipedia"}
        ):
            first = ask("varanasi kahan hai", db_path=self.db, allow_web=True)
        self.assertEqual(first["source"], "wikipedia")
        self.assertIn("Varanasi", first["reply"])
        # Second ask, web disabled: must come from memory, not fallback.
        second = ask("varanasi kahan hai", db_path=self.db, allow_web=False)
        self.assertEqual(second["source"], "memory")
        self.assertIn("Varanasi", second["reply"])
        # And the stored pair really has source wikipedia.
        pairs = {
            p["norm_question"]: p for p in memory.get_all_qa(db_path=self.db)
        }
        self.assertEqual(pairs["varanasi kahan hai"]["source"], "wikipedia")

    def test_creator_question_via_mocked_web_is_not_generic_answer(self):
        with mock.patch.object(
            websearch,
            "search",
            return_value={"text": "Guido van Rossum created Python in 1991.", "source": "wikipedia"},
        ):
            result = ask("python ka creator kaun hai", db_path=self.db, allow_web=True)
        self.assertEqual(result["source"], "wikipedia")
        self.assertIn("Guido", result["reply"])
        self.assertNotIn(PYTHON_ANSWER_MARKER, result["reply"])

    # --- Problem 5: new seeds reach an old DB ---
    def test_new_seed_reaches_existing_db(self):
        # Simulate a later seed_data.py edit: a new seed pair appears
        # after this DB was already created. init_db must pick it up.
        from kamal import seed_data

        new_pair = ("naya test sawal xyz", "Naya test jawab xyz hai.")
        with mock.patch.object(memory, "SEED_QA", list(seed_data.SEED_QA) + [new_pair]):
            memory.init_db(self.db)
        result = ask("naya test sawal xyz", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "memory")
        self.assertIn("Naya test jawab", result["reply"])

    def test_init_db_twice_does_not_overwrite_taught_answer(self):
        ask(
            "seekho: mera pasandida shahar ka jawab Mera pasandida shahar Jaipur hai",
            db_path=self.db,
            allow_web=False,
        )
        before = memory.count_qa(self.db)
        memory.init_db(self.db)
        self.assertEqual(memory.count_qa(self.db), before)
        recalled = ask("mera pasandida shahar kya hai", db_path=self.db, allow_web=False)
        self.assertIn("Jaipur", recalled["reply"])

    # --- Problem 6: seed answers cannot be overwritten by seekho: ---
    def test_seekho_does_not_overwrite_seed_answer(self):
        taught = ask(
            "seekho: python kya hai ka jawab Python ek saanp hai",
            db_path=self.db,
            allow_web=False,
        )
        self.assertEqual(taught["source"], "protected")
        self.assertIn("badla nahi ja sakta", taught["reply"])
        recalled = ask("python kya hai", db_path=self.db, allow_web=False)
        self.assertIn(PYTHON_ANSWER_MARKER, recalled["reply"])
        self.assertNotIn("saanp", recalled["reply"])

    def test_seekho_can_update_a_taught_answer(self):
        ask(
            "seekho: mera rang ka jawab Mera rang laal hai",
            db_path=self.db,
            allow_web=False,
        )
        updated = ask(
            "seekho: mera rang ka jawab Mera rang neela hai",
            db_path=self.db,
            allow_web=False,
        )
        self.assertEqual(updated["source"], "taught")
        recalled = ask("mera rang kya hai", db_path=self.db, allow_web=False)
        self.assertIn("neela", recalled["reply"])

    # --- Problem 7: Devanagari Hindi ---
    def test_devanagari_python_question(self):
        result = ask("पायथन क्या है", db_path=self.db, allow_web=False)
        # Correct answer is best; fallback is acceptable - never wrong.
        self.assertIn(result["source"], ("memory", "fallback"))
        if result["source"] == "memory":
            self.assertIn("Python", result["reply"])
        else:
            self.assertEqual(result["reply"], FALLBACK_MESSAGE)

    def test_devanagari_python_question_is_memory(self):
        result = ask("पायथन क्या है", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "memory")
        self.assertIn(PYTHON_ANSWER_MARKER, result["reply"])

    def test_devanagari_rajdhani_question(self):
        result = ask("भारत की राजधानी क्या है", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "memory")
        self.assertIn("New Delhi", result["reply"])

    # --- Problem 12: offline safety ---
    def test_offline_never_calls_web_search(self):
        with mock.patch.object(
            websearch, "search", side_effect=AssertionError("web must not be called")
        ):
            result = ask("varanasi kahan hai", db_path=self.db, allow_web=False)
        self.assertEqual(result["source"], "fallback")


class TestSafety(unittest.TestCase):
    def test_gitignore_covers_db_cache_and_venv(self):
        root = os.path.join(os.path.dirname(__file__), "..")
        with open(os.path.join(root, ".gitignore"), encoding="utf-8") as f:
            content = f.read()
        for required in ("data/*.db", "__pycache__/", "*.pyc", ".venv/"):
            self.assertIn(required, content)

    # Flask is a venv-only dependency (see run.sh / README.md). When
    # the suite runs with plain system python, skip these two tests
    # instead of failing on a missing import; they run in the venv.
    @unittest.skipUnless(
        __import__("importlib").util.find_spec("flask") is not None,
        "Flask not installed in this Python (use the .venv)",
    )
    def test_api_chat_rejects_too_long_message(self):
        from app import app as flask_app

        client = flask_app.test_client()
        resp = client.post("/api/chat", json={"message": "x" * 1001})
        self.assertEqual(resp.status_code, 400)
        self.assertIn("1000", resp.get_json()["error"])

    @unittest.skipUnless(
        __import__("importlib").util.find_spec("flask") is not None,
        "Flask not installed in this Python (use the .venv)",
    )
    def test_api_chat_rejects_empty_message(self):
        from app import app as flask_app

        client = flask_app.test_client()
        resp = client.post("/api/chat", json={"message": "   "})
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main()
