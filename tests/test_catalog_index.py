"""Existing catalogs gain an index without changing event identities or parents."""
import json
import sqlite3

from database.drive_store import DriveStore


def test_existing_catalog_indexes_all_branches_and_collection_identity(tmp_path):
    path = tmp_path / 'legacy.sqlite3'
    events = [
        {'id': 'base', 'table': 'setups', 'key': 'same', 'parents': []},
        {'id': 'left', 'table': 'setups', 'key': 'same', 'parents': ['base']},
        {'id': 'right', 'table': 'setups', 'key': 'same', 'parents': ['base']},
        {'id': 'other-table', 'table': 'tracks', 'key': 'same', 'parents': []},
        {'id': 'other-key', 'table': 'setups', 'key': 'different', 'parents': []},
    ]
    with sqlite3.connect(path) as connection:
        connection.execute('CREATE TABLE events (id TEXT PRIMARY KEY, body TEXT NOT NULL, uploaded INTEGER NOT NULL DEFAULT 0)')
        connection.executemany('INSERT INTO events(id,body) VALUES (?,?)',
                               [(event['id'], json.dumps(event)) for event in events])
    store = DriveStore(path)
    with store.connection() as connection:
        saved = store._append(connection, 'setups', None, {'id': 'same'})
        assert set(saved['parents']) == {'left', 'right'}
        existing = [json.loads(row[0]) for row in connection.execute(
            'SELECT body FROM events WHERE id != ?', (saved['id'],))]
        assert existing == events
        plan = connection.execute(
            "EXPLAIN QUERY PLAN SELECT body FROM events WHERE json_extract(body, '$.table')=? "
            "AND json_extract(body, '$.key')=?", ('setups', 'same')).fetchall()
        assert any('events_record' in row[3] for row in plan)
    reopened = DriveStore(path)
    with reopened.connection() as connection:
        following = reopened._append(connection, 'setups', {'id': 'same'}, {'id': 'same', 'notes': 'new'})
        assert following['parents'] == [saved['id']]
