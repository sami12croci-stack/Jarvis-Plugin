import tempfile
import unittest
from pathlib import Path

from jarvis.memory import MemoryStore
from jarvis.router import choose_route
from jarvis.engine import _validate_messages, JarvisError


class MemoryStoreTests(unittest.TestCase):
    def test_save_search_and_forget(self):
        with tempfile.TemporaryDirectory() as folder:
            store = MemoryStore(str(Path(folder) / "memory.sqlite3"))
            self.assertTrue(store.save("lingua", "Preferisce risposte in italiano")["saved"])
            self.assertEqual(len(store.search("in che lingua rispondere")), 1)
            self.assertTrue(store.forget("lingua"))
            self.assertEqual(store.search("italiano"), [])

    def test_reject_empty_key(self):
        with tempfile.TemporaryDirectory() as folder:
            store = MemoryStore(str(Path(folder) / "memory.sqlite3"))
            with self.assertRaises(ValueError):
                store.save(" ", "valore")

    def test_memory_count(self):
        with tempfile.TemporaryDirectory() as folder:
            store = MemoryStore(str(Path(folder) / "memory.sqlite3"))
            store.save("CPU", "Intel i5-12500")
            self.assertEqual(store.count(), 1)

    def test_reject_credentials(self):
        with tempfile.TemporaryDirectory() as folder:
            store = MemoryStore(str(Path(folder) / "memory.sqlite3"))
            with self.assertRaises(ValueError):
                store.save("API key", "a value that must not be stored")


class RouterTests(unittest.TestCase):
    def test_coding_route(self):
        self.assertEqual(choose_route("Aiutami a fare debug del codice Python").task, "coding")

    def test_reasoning_route(self):
        self.assertEqual(choose_route("Analizza in profondità questo problema").task, "reasoning")

    def test_manual_model(self):
        route = choose_route("una domanda generica", "provider/model-test")
        self.assertEqual(route.model, "provider/model-test")
        self.assertEqual(route.task, "manual")

    def test_invalid_manual_model(self):
        with self.assertRaises(ValueError):
            choose_route("test", "model id with spaces")


class MessageValidationTests(unittest.TestCase):
    def test_reasoning_details_are_preserved(self):
        details = [{"type": "reasoning.text", "text": "opaque provider data"}]
        clean = _validate_messages([
            {"role": "user", "content": "Ciao"},
            {"role": "assistant", "content": "Salve", "reasoning_details": details},
            {"role": "user", "content": "Continua"},
        ])
        self.assertEqual(clean[-2]["reasoning_details"], details)

    def test_last_message_must_be_user(self):
        with self.assertRaises(JarvisError):
            _validate_messages([{"role": "assistant", "content": "Risposta"}])


if __name__ == "__main__":
    unittest.main()
