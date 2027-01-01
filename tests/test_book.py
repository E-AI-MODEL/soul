"""Run browser-free geometry, state and gesture regression tests in existing CI."""
from pathlib import Path
import subprocess
import unittest

class BookTests(unittest.TestCase):
    def test_book_javascript(self):
        subprocess.run(["node","--test",str(Path(__file__).with_name("book.test.cjs"))],check=True)
