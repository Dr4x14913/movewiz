"""One-off schema upgrades applied at boot.

db.create_all() only creates missing tables, it never alters existing
ones, so column changes made after a database is already deployed have
to be applied here, at startup.
"""

import logging

from sqlalchemy import inspect, text

from .extensions import db

logger = logging.getLogger('movewiz')


# Audit timestamps: createdAt is stamped once, updatedAt is refreshed by MySQL
# on every UPDATE so the last modification is always traceable.
AUDIT_COLUMNS = {
    'events': [
        ('createdAt', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP'),
        ('updatedAt', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP '
                      'ON UPDATE CURRENT_TIMESTAMP'),
    ],
    'participants': [
        ('createdAt', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP'),
        ('updatedAt', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP '
                      'ON UPDATE CURRENT_TIMESTAMP'),
    ],
}


def ensure_schema():
    inspector = inspect(db.engine)
    tables = set(inspector.get_table_names())

    if 'events' in tables:
        columns = {column['name'] for column in inspector.get_columns('events')}
        if 'active' not in columns:
            logger.info('Adding events.active column (one-time schema upgrade)')
            with db.engine.begin() as conn:
                conn.execute(text(
                    'ALTER TABLE events ADD COLUMN active TINYINT(1) '
                    'NOT NULL DEFAULT 1'
                ))
        if 'organizerNotify' not in columns:
            logger.info('Adding events.organizerNotify column (one-time schema upgrade)')
            with db.engine.begin() as conn:
                conn.execute(text(
                    # Existing events keep the historical behavior: the
                    # organizer was always notified of new registrations.
                    'ALTER TABLE events ADD COLUMN organizerNotify TINYINT(1) '
                    'NOT NULL DEFAULT 1'
                ))

    for table, column_specs in AUDIT_COLUMNS.items():
        if table not in tables:
            # Fresh installs get the columns from db.create_all().
            continue
        existing = {column['name'] for column in inspector.get_columns(table)}
        for name, ddl in column_specs:
            if name in existing:
                continue
            logger.info('Adding %s.%s column (one-time schema upgrade)', table, name)
            with db.engine.begin() as conn:
                conn.execute(text(f'ALTER TABLE {table} ADD COLUMN {name} {ddl}'))
