import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import internet_search as s


class SearchTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        patcher = mock.patch.object(s, "HISTORY_FILE", os.path.join(self.tmp.name, "h.json"))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        # Never open a real browser during tests.
        self.opened = []
        patcher2 = mock.patch.object(s, "open_browser", side_effect=lambda u: self.opened.append(u) or True)
        patcher2.start()
        self.addCleanup(patcher2.stop)

    def run_quiet(self, fn, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            result = fn(*args)
        return result, buf.getvalue()


class TestBuildUrl(unittest.TestCase):
    def test_phrase_becomes_google_search(self):
        url, site = s.build_url("hello world & more")
        self.assertEqual(url, "https://www.google.com/search?q=hello+world+%26+more")
        self.assertEqual(site, "google.com")

    def test_domain_opens_directly_with_https(self):
        self.assertEqual(s.build_url("github.com"), ("https://github.com", "github.com"))

    def test_full_url_and_www_stripped(self):
        self.assertEqual(s.build_url("https://www.python.org/downloads"),
                         ("https://www.python.org/downloads", "python.org"))

    def test_sentence_with_dot_is_a_search(self):
        url, site = s.build_url("what is python. really")
        self.assertEqual(site, "google.com")


class TestSearch(SearchTestCase):
    def test_search_opens_browser_and_records_history(self):
        ok, _ = self.run_quiet(s.search, "cats")
        self.assertTrue(ok)
        self.assertEqual(self.opened, ["https://www.google.com/search?q=cats"])
        history = s.load_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["query"], "cats")
        self.assertEqual(history[0]["site"], "google.com")

    def test_history_has_parseable_timestamp(self):
        self.run_quiet(s.search, "cats")
        from datetime import datetime
        datetime.strptime(s.load_history()[0]["visited"], "%Y-%m-%d %H:%M:%S")

    def test_empty_search_does_nothing(self):
        ok, out = self.run_quiet(s.search, "   ")
        self.assertFalse(ok)
        self.assertEqual(self.opened, [])
        self.assertEqual(s.load_history(), [])

    def test_failed_browser_prints_url_and_skips_history(self):
        with mock.patch.object(s, "open_browser", return_value=False):
            ok, out = self.run_quiet(s.search, "cats")
        self.assertFalse(ok)
        self.assertIn("https://www.google.com/search?q=cats", out)
        self.assertEqual(s.load_history(), [])

    def test_history_accumulates_in_order(self):
        self.run_quiet(s.search, "one")
        self.run_quiet(s.search, "github.com")
        self.assertEqual([e["query"] for e in s.load_history()], ["one", "github.com"])


class TestHistory(SearchTestCase):
    def test_view_empty(self):
        _, out = self.run_quiet(s.view_history)
        self.assertIn("No search history", out)

    def test_view_shows_site_query_and_time(self):
        self.run_quiet(s.search, "github.com")
        _, out = self.run_quiet(s.view_history)
        self.assertIn("github.com", out)
        self.assertIn(s.load_history()[0]["visited"], out)

    def test_corrupt_history_file_is_treated_as_empty(self):
        with open(s.HISTORY_FILE, "w") as f:
            f.write("{not json")
        self.assertEqual(s.load_history(), [])

    def test_rerun_opens_same_url_and_adds_entry(self):
        self.run_quiet(s.search, "cats")
        self.run_quiet(s.search, "dogs")
        with mock.patch("builtins.input", return_value="1"):
            self.run_quiet(s.rerun_search)
        self.assertEqual(self.opened[-1], "https://www.google.com/search?q=cats")
        self.assertEqual(len(s.load_history()), 3)

    def test_rerun_invalid_choices(self):
        self.run_quiet(s.search, "cats")
        for bad in ("9", "0", "abc", ""):
            with mock.patch("builtins.input", return_value=bad):
                self.run_quiet(s.rerun_search)
        self.assertEqual(len(self.opened), 1)

    def test_clear_requires_confirmation(self):
        self.run_quiet(s.search, "cats")
        with mock.patch("builtins.input", return_value="n"):
            self.run_quiet(s.clear_history)
        self.assertEqual(len(s.load_history()), 1)
        with mock.patch("builtins.input", return_value="y"):
            self.run_quiet(s.clear_history)
        self.assertEqual(s.load_history(), [])
        with open(s.HISTORY_FILE) as f:
            self.assertEqual(json.load(f), [])


class TestMenu(SearchTestCase):
    def drive(self, inputs):
        with mock.patch("builtins.input", side_effect=inputs), \
             mock.patch.object(s, "clear_screen"):
            return self.run_quiet(s.search_menu)

    def test_new_search_then_back(self):
        self.drive(["1", "cats", "", "5"])
        self.assertEqual(len(self.opened), 1)

    def test_invalid_option_then_back(self):
        _, out = self.drive(["x", "", "5"])
        self.assertIn("not an option", out)

    def test_view_and_clear_via_menu(self):
        self.drive(["1", "cats", "", "2", "", "4", "y", "", "5"])
        self.assertEqual(s.load_history(), [])


class TestBrowserOpening(unittest.TestCase):
    def test_uses_wslview_when_available(self):
        with mock.patch("shutil.which", side_effect=lambda n: "/x/wslview" if n == "wslview" else None), \
             mock.patch("subprocess.run") as run:
            self.assertTrue(s.open_browser("https://a.com"))
        run.assert_called_once_with(["wslview", "https://a.com"], check=False)

    def test_falls_back_to_explorer_in_wsl(self):
        with mock.patch("shutil.which", side_effect=lambda n: "/x/explorer.exe" if n == "explorer.exe" else None), \
             mock.patch("subprocess.run") as run:
            self.assertTrue(s.open_browser("https://a.com"))
        run.assert_called_once_with(["explorer.exe", "https://a.com"], check=False)

    def test_falls_back_to_webbrowser(self):
        with mock.patch("shutil.which", return_value=None), \
             mock.patch("webbrowser.open", return_value=False) as wb:
            self.assertFalse(s.open_browser("https://a.com"))
        wb.assert_called_once_with("https://a.com")


class TestMainMenuHookUp(unittest.TestCase):
    """menu.py option 2 must launch the search menu, and power off must exit."""

    def run_menu(self, inputs):
        import runpy
        calls = []
        with mock.patch("builtins.input", side_effect=inputs), \
             mock.patch("os.system"), \
             mock.patch("internet_search.search_menu", side_effect=lambda: calls.append(1)):
            with redirect_stdout(io.StringIO()):
                runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "menu.py"),
                               run_name="__main__")
        return calls

    def test_option_2_launches_search_menu_and_returns(self):
        # welcome Enter, pick 2 (search), pick 4 (power off)
        self.assertEqual(self.run_menu(["", "2", "4"]), [1])


if __name__ == "__main__":
    unittest.main()
