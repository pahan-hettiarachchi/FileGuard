import sqlite3
import unittest
import tempfile
from pathlib import Path
from monitor import file_hash, setup, update


class MonitorTests(unittest.TestCase):
    def test_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'sample.txt'
            p.write_bytes(b'hello')
            first = file_hash(p)
            self.assertEqual(first, file_hash(p))
            p.write_bytes(b'changed')
            self.assertNotEqual(first, file_hash(p))

    def test_events(self):
        with sqlite3.connect(':memory:') as db:
            setup(db)
            self.assertEqual(update(db, {'a': 'h1'}), [])
            self.assertEqual(update(db, {'a': 'h1'}), [])
            changes = update(db, {'a': 'h2', 'b': 'h3'})
            self.assertEqual([c[0] for c in changes], ['MODIFIED', 'CREATED'])
            self.assertEqual(update(db, {})[0][0], 'DELETED')
            self.assertEqual(update(db, {'c': 'h4'})[0][0], 'CREATED')
            self.assertEqual(
                db.execute('SELECT COUNT(*) FROM alerts').fetchone()[0], 5
            )


if __name__ == '__main__':
    unittest.main()