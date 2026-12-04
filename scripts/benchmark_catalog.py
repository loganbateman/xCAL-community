"""Measure local append cost with synthetic history, without touching user data."""
import json
from pathlib import Path
import statistics
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from database.drive_store import DriveStore


def main():
    with TemporaryDirectory(prefix='xcal-benchmark-') as directory:
        for count in (100, 1000, 10000):
            store = DriveStore(Path(directory) / f'{count}.sqlite3')
            with store.connection() as connection:
                events = []
                for index in range(count):
                    key = f'setup-{index % 100}'
                    event = {'schema': 1, 'id': str(index), 'table': 'setups', 'key': key,
                             'parents': [str(index - 100)] if index >= 100 else [],
                             'before': None, 'after': {'id': key, 'notes': 'x' * 2000},
                             'created_at': '2026-01-01T00:00:00Z', 'resolves': []}
                    events.append((str(index), json.dumps(event)))
                connection.executemany('INSERT INTO events(id,body,uploaded) VALUES (?,?,1)', events)
            samples = []
            with store.connection() as connection:
                for _ in range(20):
                    started = perf_counter()
                    store._append(connection, 'setups', None, {'id': 'setup-0', 'notes': 'edited'})
                    samples.append((perf_counter() - started) * 1000)
                    connection.rollback()
            print(f'{count} events: median append {statistics.median(samples):.3f} ms')


if __name__ == '__main__':
    main()
