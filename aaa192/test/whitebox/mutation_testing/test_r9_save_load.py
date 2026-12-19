"""R9 save_data / load_data - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 60 on storage.py.

Tools: Pynguin, unittest, coverage.py.
"""

import os
import tempfile
import unittest

import stock_control.reporting.storage as storage_
from aaa192.test.r9_fixtures import FileTestCase, make_store, other_store
from stock_control.reporting.storage import backup_path, load_data, save_data


class TestSaveLoadMutationTesting(FileTestCase):

    # Mutation: backup name, expected the name stock.backup.json
    def test_backup_name(self):
        self.assertEqual(
            os.path.join("data", "stock.backup.json"),
            backup_path(os.path.join("data", "stock.json")),
        )

    # Mutation: message, expected the text data saved to the file
    def test_message(self):
        self.assertEqual(
            f"data saved to {self.data_file}",
            save_data(make_store(), self.data_file),
        )

    # Mutation: not a store, expected ValueError
    def test_not_a_store(self):
        with self.assertRaises(ValueError):
            save_data({}, self.data_file)

    # every collection comes back the same, order lines included
    def test_round_trip(self):
        save_data(make_store(), self.data_file)
        loaded = load_data(self.data_file)
        expected = make_store()
        for name in (
            "products",
            "batches",
            "purchase_orders",
            "users",
            "audit_log",
        ):
            self.assertEqual(getattr(expected, name), getattr(loaded, name))

    # the second save keeps the first version as the backup
    def test_backup_made(self):
        save_data(make_store(), self.data_file)
        save_data(other_store(), self.data_file)
        self.assertIn("TLS-0001", self.read_json(self.backup_file)["products"])
        self.assertIn("PNT-0001", self.read_json(self.data_file)["products"])

    # a damaged data file is not copied over a good backup
    def test_damaged_file_not_backed_up(self):
        self.save_good(self.backup_file, make_store())
        self.write_text(self.data_file, "{bad")
        save_data(other_store(), self.data_file)
        self.assertIn("TLS-0001", self.read_json(self.backup_file)["products"])

    # a folder that is not there yet is made
    def test_new_folder(self):
        path = os.path.join(self.folder, "new", "stock.json")
        save_data(make_store(), path)
        self.assertTrue(os.path.exists(path))

    # a file name with no folder is saved in the current folder only
    def test_no_folder(self):
        here = os.getcwd()
        os.chdir(self.folder)
        try:
            save_data(make_store(), "stock.json")
            self.assertEqual(["stock.json"], os.listdir("."))
        finally:
            os.chdir(here)

    # Mutation: nothing saved yet, expected ({}, [])
    def test_nothing_saved_yet(self):
        store = load_data(self.data_file)
        self.assertEqual(({}, []), (store.products, store.movements))

    # Mutation: good file, expected "TLS-0001" in the result
    def test_good_file(self):
        save_data(make_store(), self.data_file)
        self.assertIn("TLS-0001", load_data(self.data_file).products)

    # damaged, not a dict, wrong layout or missing data file -> the
    # backup is used
    def test_backup_used(self):
        self.save_good(self.backup_file, other_store())
        for text in ("{bad", "[]", '{"products": {"X": {"bad": 1}}}', None):
            if text is None:
                os.remove(self.data_file)
            else:
                self.write_text(self.data_file, text)
            self.assertIn("PNT-0001", load_data(self.data_file).products)

    # Mutation: both damaged, expected ValueError
    def test_both_damaged(self):
        self.write_text(self.data_file, "{bad")
        self.write_text(self.backup_file, "{bad")
        with self.assertRaises(ValueError):
            load_data(self.data_file)


class TestSaveLoadPynguin(unittest.TestCase):

    def setUp(self):
        self._old_dir = os.getcwd()
        self._folder = tempfile.TemporaryDirectory()
        os.chdir(self._folder.name)

    def tearDown(self):
        os.chdir(self._old_dir)
        self._folder.cleanup()

    # Pynguin test_0
    def test_pynguin_0(self):
        with self.assertRaises(ValueError):
            storage_.save_data(
                store=set(), file_path=complex(103.6459, -2840.78)
            )

    # Pynguin test_1
    def test_pynguin_1(self):
        with self.assertRaises(TypeError):
            storage_.load_data(file_path=[])

    # Pynguin test_2
    def test_pynguin_2(self):
        var_0 = int
        with self.assertRaises(TypeError):
            storage_.backup_path(file_path=var_0)

    # Pynguin test_3
    def test_pynguin_3(self):
        with self.assertRaises(TypeError):
            storage_.load_data(
                file_path=(b"\xff\xee}\x1bM\x8dJ\xb4\x1f\x8cU\xd0\xec\x8a4"
                           b"\xf6\xcc")
            )

    # Pynguin test_7
    def test_pynguin_7(self):
        var_0 = object
        with self.assertRaises(TypeError):
            storage_.backup_path(file_path=var_0)

    # Pynguin test_15
    def test_pynguin_15(self):
        with self.assertRaises(ValueError):
            storage_.save_data(
                store={
                    ("on-time deliveries cannot exceed"
                     " total deliveries"): 1000.0,
                    "cancelled": 120,
                },
                file_path={-873, 0.8, -1},
            )

    # Pynguin test_18
    def test_pynguin_18(self):
        def var_0(*args, **kwargs):
            return False

        with self.assertRaises(ValueError):
            storage_.save_data(store=2124.68, file_path=var_0)


if __name__ == "__main__":
    unittest.main()
