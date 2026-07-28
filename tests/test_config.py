import importlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app.config as config
from app.vector_store import get_chroma_client


class ConfigurationTests(unittest.TestCase):
    def test_default_paths_are_anchored_to_project_root(self):
        with patch.dict(os.environ, {}, clear=True):
            loaded_config = importlib.reload(config)

            expected_root = Path(config.__file__).resolve().parent.parent
            self.assertEqual(loaded_config.PROJECT_ROOT, expected_root)
            self.assertEqual(
                loaded_config.DEFAULT_DATA_DIR,
                expected_root / "data",
            )
            self.assertEqual(
                loaded_config.CHROMA_PATH,
                expected_root / "data" / "chroma",
            )

        importlib.reload(config)

    def test_environment_overrides_are_applied(self):
        overrides = {
            "LOCAL_AI_DATA_DIR": "custom-data",
            "OLLAMA_BASE_URL": "http://ollama.example:11434/",
            "OLLAMA_EMBED_MODEL": "custom-embed",
            "OLLAMA_CHAT_MODEL": "custom-chat",
        }

        with patch.dict(os.environ, overrides, clear=True):
            loaded_config = importlib.reload(config)

            self.assertEqual(
                loaded_config.DATA_DIR,
                loaded_config.PROJECT_ROOT / "custom-data",
            )
            self.assertEqual(
                loaded_config.CHROMA_PATH,
                loaded_config.PROJECT_ROOT / "custom-data" / "chroma",
            )
            self.assertEqual(
                loaded_config.OLLAMA_BASE_URL,
                "http://ollama.example:11434",
            )
            self.assertEqual(
                loaded_config.OLLAMA_EMBED_MODEL,
                "custom-embed",
            )
            self.assertEqual(
                loaded_config.OLLAMA_CHAT_MODEL,
                "custom-chat",
            )

        importlib.reload(config)

    def test_chroma_directory_is_created_when_client_is_requested(self):
        with tempfile.TemporaryDirectory() as directory:
            chroma_path = Path(directory) / "nested" / "chroma"

            with patch(
                "app.vector_store.chromadb.PersistentClient"
            ) as persistent_client:
                get_chroma_client(chroma_path)

            self.assertTrue(chroma_path.is_dir())
            persistent_client.assert_called_once_with(
                path=str(chroma_path)
            )


if __name__ == "__main__":
    unittest.main()
