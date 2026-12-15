import hashlib
import sqlite3
import time
from pathlib import Path
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
WATCH = BASE / 'watched'
DB = BASE / 'fileguard.db'
INTERVAL = 3

def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as file:
        for chunk in iter(lambda: file.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()

def scan():
    result = {}
    for path in WATCH.iterdir():
        if path.is_symlink() or not path.is_file():
            continue
        result[path.name] = file_hash(path)
    return result

def setup(conn):
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS baseline (
            name TEXT PRIMARY KEY,
            hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY,
            time TEXT,
            event TEXT,
            name TEXT,
            old_hash TEXT,
            new_hash TEXT
        );
        CREATE TABLE IF NOT EXISTS state (
            id INTEGER PRIMARY KEY CHECK (id = 1)
        );
    ''')

def compare(old, new):
    changes = []
    for name in sorted(old.keys() | new.keys()):
        before, after = old.get(name), new.get(name)
        if before == after:
            continue
        if before is None:
            event = 'CREATED'
        elif after is None:
            event = 'DELETED'
        else:
            event = 'MODIFIED'
        changes.append((event, name, before, after))
    return changes

def update(conn, current):
    old = dict(conn.execute('SELECT name, hash FROM baseline'))
    initialized = conn.execute('SELECT id FROM state').fetchone()
    changes = compare(old, current) if initialized else []
    stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
    with conn:
        conn.executemany(
            'INSERT INTO alerts (time, event, name, old_hash, new_hash) VALUES (?,?,?,?,?)',
            [(stamp, *change) for change in changes]
        )
        conn.execute('DELETE FROM baseline')
        conn.executemany('INSERT INTO baseline VALUES (?,?)', current.items())
        conn.execute('INSERT OR IGNORE INTO state VALUES (1)')
    if not initialized:
        print('Initial baseline saved. No alerts for existing files.')
    for event, name, _, _ in changes:
        print(f'{stamp} | {event} | {name}', flush=True)
    return changes

def main():
    WATCH.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB)
    try:
        setup(conn)
        print(f'Monitoring: {WATCH}')
        print('Press Ctrl+C to stop.')
        while True:
            try:
                update(conn, scan())
            except OSError as error:
                print(f'Scan skipped: {error}', flush=True)
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        print('\nMonitor stopped.')
    finally:
        conn.close()

if __name__ == '__main__':
    main()