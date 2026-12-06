import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from inventory import Inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'test.db'
        self.inv = Inventory(self.path)

    def tearDown(self):
        self.inv.close()
        self.tmp.cleanup()

    def add(self):
        self.inv.add('PC-001', 'Компьютер', 'ИТ', 'Тестовый сотрудник')

    def test_persistence(self):
        self.add()
        self.inv.close()
        self.inv = Inventory(self.path)
        self.assertEqual(self.inv.list()[0]['asset_tag'], 'PC-001')

    def test_duplicate_does_not_change_original(self):
        self.add()
        with self.assertRaises(ValueError):
            self.add()
        self.assertEqual(len(self.inv.list()), 1)

    def test_empty_field_rejected(self):
        with self.assertRaises(ValueError):
            self.inv.add(' ', 'PC', 'IT', 'A')
        self.assertEqual(self.inv.list(), [])

    def test_update_and_filter(self):
        self.add()
        self.inv.add('PC-002', 'Ноутбук', 'ИТ', 'Сотрудник 2')
        self.inv.update('PC-001', department='Склад', owner='Сотрудник 3', status='repair')
        rows = self.inv.list('repair')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['owner'], 'Сотрудник 3')
        self.assertEqual(rows[0]['department'], 'Склад')

    def test_invalid_update_is_atomic(self):
        self.add()
        with self.assertRaises(ValueError):
            self.inv.update('PC-001', owner='Другой', status='invalid')
        self.assertEqual(self.inv.list()[0]['owner'], 'Тестовый сотрудник')

    def test_missing_and_empty_updates(self):
        with self.assertRaises(ValueError):
            self.inv.update('missing', status='repair')
        self.add()
        with self.assertRaises(ValueError):
            self.inv.update('PC-001')

    def test_retirement_keeps_record(self):
        self.add()
        self.inv.update('PC-001', status='retired')
        self.assertEqual(len(self.inv.list('retired')), 1)

    def test_csv_quotes_and_unicode(self):
        self.inv.add('PC-001', 'ПК, "учебный"', 'ИТ', 'Сотрудник')
        target = Path(self.tmp.name) / 'out.csv'
        self.inv.export(target)
        with target.open(encoding='utf-8-sig', newline='') as stream:
            self.assertEqual(list(csv.DictReader(stream)), self.inv.list())

    def test_sql_input_is_data(self):
        self.inv.add("'; DROP TABLE equipment; --", 'PC', 'IT', 'Test')
        self.assertEqual(len(self.inv.list()), 1)

    def test_cli_error_code(self):
        app = Path(__file__).resolve().parents[1] / 'src/inventory.py'
        result = subprocess.run([sys.executable, str(app), '--db', str(self.path),
                                 'update', 'missing', '--status', 'repair'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Карточка не найдена', result.stderr)


if __name__ == '__main__':
    unittest.main()
