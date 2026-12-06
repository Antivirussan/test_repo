"""Local computer equipment register; Python standard library only."""
import argparse
import csv
import sqlite3
import sys

STATUSES = ('active', 'repair', 'retired')
FIELDS = ('asset_tag', 'name', 'department', 'owner', 'status')


class Inventory:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute('''CREATE TABLE IF NOT EXISTS equipment (
            asset_tag TEXT PRIMARY KEY NOT NULL,
            name TEXT NOT NULL, department TEXT NOT NULL, owner TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('active','repair','retired'))
        )''')
        self.db.commit()

    def close(self):
        self.db.close()

    @staticmethod
    def clean(value):
        value = value.strip()
        if not value:
            raise ValueError('Обязательные поля не могут быть пустыми')
        return value

    def add(self, asset_tag, name, department, owner):
        values = tuple(self.clean(v) for v in (asset_tag, name, department, owner))
        try:
            with self.db:
                self.db.execute('INSERT INTO equipment VALUES (?, ?, ?, ?, ?)', (*values, 'active'))
        except sqlite3.IntegrityError as exc:
            raise ValueError('Инвентарный номер уже существует') from exc

    def list(self, status=None):
        if status is not None and status not in STATUSES:
            raise ValueError('Неизвестный статус')
        if status:
            rows = self.db.execute('SELECT * FROM equipment WHERE status=? ORDER BY asset_tag', (status,))
        else:
            rows = self.db.execute('SELECT * FROM equipment ORDER BY asset_tag')
        return [dict(row) for row in rows]

    def update(self, asset_tag, department=None, owner=None, status=None):
        changes = {k: self.clean(v) for k, v in
                   {'department': department, 'owner': owner, 'status': status}.items() if v is not None}
        if not changes:
            raise ValueError('Укажите хотя бы одно изменение')
        if 'status' in changes and changes['status'] not in STATUSES:
            raise ValueError('Неизвестный статус')
        # Column names come only from the fixed mapping above; values are parameters.
        assignments = ', '.join(f'{key}=?' for key in changes)
        with self.db:
            result = self.db.execute(f'UPDATE equipment SET {assignments} WHERE asset_tag=?',
                                     (*changes.values(), self.clean(asset_tag)))
            if result.rowcount == 0:
                raise ValueError('Карточка не найдена')

    def export(self, path):
        with open(path, 'w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(self.list())


def main(argv=None):
    parser = argparse.ArgumentParser(description='Учёт компьютерной техники')
    parser.add_argument('--db', default='inventory.db', help='Путь к базе SQLite')
    commands = parser.add_subparsers(dest='command', required=True)
    add = commands.add_parser('add', help='Добавить технику')
    for field in FIELDS[:4]:
        add.add_argument(field)
    listing = commands.add_parser('list', help='Показать технику')
    listing.add_argument('--status', choices=STATUSES)
    update = commands.add_parser('update', help='Изменить карточку')
    update.add_argument('asset_tag')
    update.add_argument('--department')
    update.add_argument('--owner')
    update.add_argument('--status', choices=STATUSES)
    export = commands.add_parser('export', help='Выгрузить CSV')
    export.add_argument('path')
    args = parser.parse_args(argv)
    inventory = None
    try:
        inventory = Inventory(args.db)
        if args.command == 'add':
            inventory.add(args.asset_tag, args.name, args.department, args.owner)
            print('Карточка добавлена')
        elif args.command == 'list':
            print('\t'.join(FIELDS))
            for row in inventory.list(args.status):
                print('\t'.join(row[field] for field in FIELDS))
        elif args.command == 'update':
            inventory.update(args.asset_tag, args.department, args.owner, args.status)
            print('Карточка обновлена')
        else:
            inventory.export(args.path)
            print('CSV сохранён:', args.path)
        return 0
    except (ValueError, sqlite3.Error, OSError) as exc:
        print('Ошибка:', exc, file=sys.stderr)
        return 2
    finally:
        if inventory is not None:
            inventory.close()


if __name__ == '__main__':
    sys.exit(main())
