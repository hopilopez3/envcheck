import tempfile
import unittest
from pathlib import Path

from envcheck.cli import main, validate_env


class EnvCheckTests(unittest.TestCase):
    def test_valid_env_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ex = root / ".env.example"
            env = root / ".env"
            ex.write_text("API_KEY=\nDEBUG=false\n", encoding="utf-8")
            env.write_text('API_KEY="secret123"\nDEBUG=true\n', encoding="utf-8")

            errors, warnings = validate_env(env, ex)
            self.assertEqual(errors, [])
            self.assertEqual(warnings, [])

    def test_missing_and_empty_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ex = root / ".env.example"
            env = root / ".env"
            ex.write_text("API_KEY=\nDB_URL=\n", encoding="utf-8")
            env.write_text("API_KEY=\n", encoding="utf-8")

            errors, _ = validate_env(env, ex)
            self.assertEqual(len(errors), 2)

    def test_strict_rejects_extra_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ex = root / ".env.example"
            env = root / ".env"
            ex.write_text("API_KEY=\n", encoding="utf-8")
            env.write_text("API_KEY=abc\nEXTRA_VAR=1\n", encoding="utf-8")

            exit_code = main(["--env", str(env), "--example", str(ex), "--strict"])
            self.assertEqual(exit_code, 1)


if __name__ == "__main__":
    unittest.main()
