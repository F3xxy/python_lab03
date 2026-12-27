import json
import unittest
from dataclasses import FrozenInstanceError, asdict, replace
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from library.catalog import Catalog
from library.errors import (
    AbsenceIDError, CorruptedFileError, DuplicateIDError,
    InvalidBookError, UnsupportedVersionError,
)
from library.models import Book
from library.storage import load, save


class TestLibrary(unittest.TestCase):
    def setUp(self):
        self.a = Book("A", "Идиот", "Роман", 1869, "Достоевский", 640)
        self.b = Book("B", "Война и мир", "Роман", 1869, "Толстой", 1300)
        self.c = Catalog()
        self.c.add(self.a)
        self.c.add(self.b)
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "books.json"

    def test_book(self):
        self.assertEqual(self.a.pages, 640)
        with self.assertRaises(FrozenInstanceError):
            self.a.id = "X"
        for field in ("id", "title", "category", "author"):
            for value in ("", "  ", None, 12):
                with self.subTest(field=field, value=value):
                    with self.assertRaises(InvalidBookError):
                        replace(self.a, **{field: value})
        for field in ("year", "pages"):
            for value in (0, -1, True, 1.5, "12", None):
                with self.subTest(field=field, value=value):
                    with self.assertRaises(InvalidBookError):
                        replace(self.a, **{field: value})
        with self.assertRaises(InvalidBookError):
            replace(self.a, year=date.today().year + 1)

    def test_operations(self):
        self.assertIs(self.c.get("A"), self.a)
        with self.assertRaises(DuplicateIDError):
            self.c.add(replace(self.a, title="Другое название"))
        with self.assertRaises(InvalidBookError):
            self.c.add(None)
        self.assertEqual(len(self.c), 2)
        self.c.remove("A")
        self.assertNotIn("A", self.c)
        for method in (self.c.get, self.c.remove):
            with self.assertRaises(AbsenceIDError):
                method("A")

    def test_search(self):
        self.c.add(replace(self.a, id="C", category="Проза"))
        self.assertEqual(self.c.find_by_name("мИР"), [self.b])
        self.assertEqual(self.c.find_by_category("Роман"), [self.a, self.b])
        self.c.find_by_category("Роман").clear()
        self.c.find_by_name("").clear()
        self.assertEqual(len(self.c), 3)
        self.assertEqual(self.c.find_by_category("Роман"), [self.a, self.b])

    def test_index_and_order(self):
        self.c.remove("A")
        self.assertEqual(self.c.find_by_category("Роман"), [self.b])
        self.c.add(self.a)
        self.assertEqual(list(self.c), [self.b, self.a])
        self.assertEqual(self.c.find_by_category("Роман"), [self.b, self.a])
        self.c.remove("A")
        self.c.remove("B")
        self.assertEqual(self.c.find_by_category("Роман"), [])

    def test_undo(self):
        self.c.remove("A")
        with self.assertRaises(AbsenceIDError):
            self.c.remove("X")
        self.assertTrue(self.c.undo())
        self.assertEqual(list(self.c), [self.a, self.b])
        self.assertEqual(self.c.find_by_category("Роман"), [self.a, self.b])
        self.assertFalse(self.c.undo())

    def test_undo_first_add(self):
        other = Catalog()
        self.assertFalse(other.undo())
        other.add(self.a)
        self.assertTrue(other.undo())
        self.assertEqual(len(other), 0)
        self.assertEqual(len(self.c), 2)

    def test_round_trip(self):
        save(self.c, self.path)
        self.c.remove("A")
        load(self.c, self.path)
        self.assertEqual(list(self.c), [self.a, self.b])
        self.assertEqual(self.c.find_by_category("Роман"), [self.a, self.b])
        self.assertTrue(self.c.undo())
        self.assertEqual(list(self.c), [self.b])

    def test_corruption(self):
        row = asdict(self.a)
        for rows in ([row, {}], [row, row], [row, None],
                     [row, asdict(self.b) | {"pages": -1}]):
            self.path.write_text(json.dumps({"format_version": 1, "books": rows}),
                                 encoding="utf-8")
            with self.assertRaises(CorruptedFileError):
                load(self.c, self.path)
            self.assertEqual(list(self.c), [self.a, self.b])
            self.assertEqual(self.c.find_by_category("Роман"), [self.a, self.b])
        self.assertTrue(self.c.undo())
        self.assertEqual(list(self.c), [self.a])

    def test_document(self):
        for text in ("{", "[]", "{}", '{"format_version": true, "books": []}',
                     '{"format_version": 1, "books": {}}'):
            self.path.write_text(text, encoding="utf-8")
            with self.assertRaises(CorruptedFileError):
                load(self.c, self.path)
        self.path.write_text('{"format_version": 2}', encoding="utf-8")
        with self.assertRaises(UnsupportedVersionError):
            load(self.c, self.path)
        self.assertEqual(list(self.c), [self.a, self.b])
