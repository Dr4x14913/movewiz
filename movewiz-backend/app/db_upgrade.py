"""One-off schema upgrades applied at boot.

db.create_all() only creates missing tables, it never alters existing
ones, so column changes made after a database is already deployed have
to be applied here, at startup.
"""

import logging

from sqlalchemy import inspect, text

from .extensions import db

logger = logging.getLogger('movewiz')


def ensure_schema():
    inspector = inspect(db.engine)
    if 'events' not in inspector.get_table_names():
        return

    columns = {column['name'] for column in inspector.get_columns('events')}
    if 'active' not in columns:
        logger.info('Adding events.active column (one-time schema upgrade)')
        with db.engine.begin() as conn:
            conn.execute(text(
                'ALTER TABLE events ADD COLUMN active TINYINT(1) '
                'NOT NULL DEFAULT 1'
            ))
