"""
Database Migration Tool
Track applied migrations, apply pending migrations in order,
support rollback, validate migrations, handle transactions
"""

import os
import sqlite3
import hashlib
import re
from typing import List, Optional, Dict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class Migration:
    """Migration metadata"""
    version: str
    name: str
    up_sql: str
    down_sql: Optional[str] = None
    checksum: Optional[str] = None
    applied_at: Optional[datetime] = None

    def calculate_checksum(self) -> str:
        """Calculate checksum of migration SQL"""
        content = f"{self.up_sql}{self.down_sql or ''}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]


class MigrationManager:
    """
    Database migration manager
    Handles tracking, applying, and rolling back migrations
    """

    def __init__(self, db_path: str, migrations_dir: str):
        self.db_path = db_path
        self.migrations_dir = Path(migrations_dir)
        self.migrations_dir.mkdir(exist_ok=True)
        self._ensure_migrations_table()

    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        return sqlite3.connect(self.db_path)

    def _ensure_migrations_table(self):
        """Create migrations tracking table if not exists"""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    checksum TEXT NOT NULL,
                    applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def get_applied_migrations(self) -> List[Dict]:
        """Get list of applied migrations"""
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT version, name, checksum, applied_at
                FROM schema_migrations
                ORDER BY version
            """)
            return [
                {
                    "version": row[0],
                    "name": row[1],
                    "checksum": row[2],
                    "applied_at": row[3]
                }
                for row in cursor.fetchall()
            ]

    def get_pending_migrations(self) -> List[Migration]:
        """Get list of pending migrations"""
        applied = {m["version"] for m in self.get_applied_migrations()}
        all_migrations = self.load_migrations_from_dir()
        return [m for m in all_migrations if m.version not in applied]

    def load_migrations_from_dir(self) -> List[Migration]:
        """Load all migration files from directory"""
        migrations = []

        for file_path in sorted(self.migrations_dir.glob("*.sql")):
            migration = self._parse_migration_file(file_path)
            if migration:
                migrations.append(migration)

        return migrations

    def _parse_migration_file(self, file_path: Path) -> Optional[Migration]:
        """
        Parse migration file
        Expected format:
        -- migration: <name>
        -- up:
        CREATE TABLE ...
        -- down:
        DROP TABLE ...
        """
        content = file_path.read_text()

        # Extract version from filename (e.g., 001_create_users.sql)
        match = re.match(r'(\d+)_(.+)\.sql', file_path.name)
        if not match:
            return None

        version = match.group(1)
        name = match.group(2).replace('_', ' ')

        # Split into up and down sections
        parts = re.split(r'--\s*(?:down|DOWN):\s*\n', content, maxsplit=1)

        if len(parts) == 2:
            up_section = parts[0]
            down_sql = parts[1].strip()
        else:
            up_section = content
            down_sql = None

        # Extract up SQL (after -- up: marker)
        up_match = re.search(r'--\s*(?:up|UP):\s*\n(.*)', up_section, re.DOTALL)
        if up_match:
            up_sql = up_match.group(1).strip()
        else:
            # No marker, entire file is up migration
            up_sql = content.strip()

        migration = Migration(
            version=version,
            name=name,
            up_sql=up_sql,
            down_sql=down_sql
        )
        migration.checksum = migration.calculate_checksum()

        return migration

    def validate_migrations(self) -> bool:
        """
        Validate that applied migrations haven't changed
        Returns True if all valid, False if any mismatch
        """
        applied = {m["version"]: m for m in self.get_applied_migrations()}
        all_migrations = self.load_migrations_from_dir()

        for migration in all_migrations:
            if migration.version in applied:
                stored_checksum = applied[migration.version]["checksum"]
                if migration.checksum != stored_checksum:
                    print(f"[ERROR] Migration {migration.version} checksum mismatch!")
                    print(f"  Stored:  {stored_checksum}")
                    print(f"  Current: {migration.checksum}")
                    return False

        return True

    def migrate_up(self, target_version: Optional[str] = None):
        """
        Apply pending migrations up to target version (or all if None)
        Uses transactions for safety
        """
        # Validate existing migrations
        if not self.validate_migrations():
            raise Exception("Migration validation failed. Cannot proceed.")

        pending = self.get_pending_migrations()

        if target_version:
            pending = [m for m in pending if m.version <= target_version]

        if not pending:
            print("[Migrations] No pending migrations")
            return

        print(f"[Migrations] Applying {len(pending)} migration(s)...")

        for migration in pending:
            print(f"  Applying {migration.version}: {migration.name}")
            self._apply_migration(migration)

        print("[Migrations] All migrations applied successfully")

    def _apply_migration(self, migration: Migration):
        """Apply a single migration within transaction"""
        conn = self._get_connection()
        try:
            # Execute migration SQL
            conn.executescript(migration.up_sql)

            # Record in migrations table
            conn.execute("""
                INSERT INTO schema_migrations (version, name, checksum)
                VALUES (?, ?, ?)
            """, (migration.version, migration.name, migration.checksum))

            conn.commit()

        except Exception as e:
            conn.rollback()
            raise Exception(f"Migration {migration.version} failed: {e}")
        finally:
            conn.close()

    def rollback(self, target_version: Optional[str] = None):
        """
        Rollback migrations to target version
        If target_version is None, rollback last migration
        """
        applied = self.get_applied_migrations()

        if not applied:
            print("[Migrations] No migrations to rollback")
            return

        if target_version is None:
            # Rollback last migration
            to_rollback = [applied[-1]]
        else:
            # Rollback all migrations after target
            to_rollback = [m for m in applied if m["version"] > target_version]
            to_rollback.reverse()  # Rollback in reverse order

        if not to_rollback:
            print(f"[Migrations] Already at version {target_version}")
            return

        print(f"[Migrations] Rolling back {len(to_rollback)} migration(s)...")

        for migration_info in to_rollback:
            # Load migration file to get down SQL
            all_migrations = {m.version: m for m in self.load_migrations_from_dir()}
            migration = all_migrations.get(migration_info["version"])

            if not migration or not migration.down_sql:
                raise Exception(
                    f"Cannot rollback {migration_info['version']}: no down migration"
                )

            print(f"  Rolling back {migration.version}: {migration.name}")
            self._rollback_migration(migration)

        print("[Migrations] Rollback completed")

    def _rollback_migration(self, migration: Migration):
        """Rollback a single migration"""
        conn = self._get_connection()
        try:
            # Execute down SQL
            conn.executescript(migration.down_sql)

            # Remove from migrations table
            conn.execute("""
                DELETE FROM schema_migrations
                WHERE version = ?
            """, (migration.version,))

            conn.commit()

        except Exception as e:
            conn.rollback()
            raise Exception(f"Rollback of {migration.version} failed: {e}")
        finally:
            conn.close()

    def status(self):
        """Display migration status"""
        applied = {m["version"]: m for m in self.get_applied_migrations()}
        all_migrations = self.load_migrations_from_dir()

        print("\nMigration Status:")
        print("-" * 60)
        print(f"{'Version':<10} {'Status':<12} {'Name':<30} {'Applied At'}")
        print("-" * 60)

        for migration in all_migrations:
            if migration.version in applied:
                status = "✓ Applied"
                applied_at = applied[migration.version]["applied_at"]
            else:
                status = "  Pending"
                applied_at = ""

            print(f"{migration.version:<10} {status:<12} {migration.name:<30} {applied_at}")

        print("-" * 60)
        print(f"Total: {len(all_migrations)} migrations, "
              f"{len(applied)} applied, "
              f"{len(all_migrations) - len(applied)} pending")

    def create_migration(self, name: str) -> str:
        """Generate a new migration file template"""
        # Get next version number
        existing = self.load_migrations_from_dir()
        if existing:
            last_version = max(int(m.version) for m in existing)
            version = f"{last_version + 1:03d}"
        else:
            version = "001"

        # Create filename
        filename = f"{version}_{name.replace(' ', '_').lower()}.sql"
        file_path = self.migrations_dir / filename

        # Template
        template = f"""-- migration: {name}
-- up:
CREATE TABLE example (
    id INTEGER PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- down:
DROP TABLE example;
"""

        file_path.write_text(template)
        print(f"[Migrations] Created: {filename}")
        return str(file_path)


def test_migration_manager():
    """Test migration manager"""
    print("Testing Database Migration Tool...")
    print("=" * 60)

    # Setup
    import tempfile
    import shutil

    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "test.db")
    migrations_dir = os.path.join(temp_dir, "migrations")

    try:
        manager = MigrationManager(db_path, migrations_dir)

        # Test 1: Create migrations
        print("\n--- Test 1: Create Migration Templates ---")
        manager.create_migration("create_users")
        manager.create_migration("create_posts")
        migrations = manager.load_migrations_from_dir()
        assert len(migrations) == 2, "Should have 2 migrations"
        print(f"✓ Created {len(migrations)} migration templates")

        # Customize migrations
        (Path(migrations_dir) / "001_create_users.sql").write_text("""
-- up:
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    email TEXT NOT NULL
);

-- down:
DROP TABLE users;
""")

        (Path(migrations_dir) / "002_create_posts.sql").write_text("""
-- up:
CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    title TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- down:
DROP TABLE posts;
""")

        # Test 2: Status before applying
        print("\n--- Test 2: Initial Status ---")
        manager.status()

        # Test 3: Apply migrations
        print("\n--- Test 3: Apply All Migrations ---")
        manager.migrate_up()

        # Verify tables created
        conn = manager._get_connection()
        cursor = conn.execute("""
            SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'
        """)
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()

        assert "users" in tables, "users table should exist"
        assert "posts" in tables, "posts table should exist"
        print(f"✓ Created tables: {', '.join(tables)}")

        # Test 4: Status after applying
        print("\n--- Test 4: Status After Migration ---")
        manager.status()

        applied = manager.get_applied_migrations()
        assert len(applied) == 2, "Should have 2 applied migrations"
        print("✓ All migrations applied")

        # Test 5: Pending migrations (none)
        print("\n--- Test 5: Check Pending ---")
        pending = manager.get_pending_migrations()
        assert len(pending) == 0, "Should have no pending migrations"
        print("✓ No pending migrations")

        # Test 6: Validation
        print("\n--- Test 6: Validate Migrations ---")
        assert manager.validate_migrations(), "Validation should pass"
        print("✓ Migration validation passed")

        # Test 7: Rollback last migration
        print("\n--- Test 7: Rollback Last Migration ---")
        manager.rollback()

        # Verify posts table removed
        conn = manager._get_connection()
        cursor = conn.execute("""
            SELECT name FROM sqlite_master WHERE type='table' AND name='posts'
        """)
        assert cursor.fetchone() is None, "posts table should not exist"
        conn.close()
        print("✓ Rolled back successfully")

        # Test 8: Re-apply
        print("\n--- Test 8: Re-apply Migration ---")
        manager.migrate_up()
        applied = manager.get_applied_migrations()
        assert len(applied) == 2, "Should have 2 migrations again"
        print("✓ Re-applied migration")

        # Test 9: Rollback to version
        print("\n--- Test 9: Rollback to Specific Version ---")
        manager.rollback(target_version="001")
        applied = manager.get_applied_migrations()
        assert len(applied) == 1, "Should have 1 migration"
        assert applied[0]["version"] == "001", "Should be at version 001"
        print("✓ Rolled back to version 001")

        # Final status
        print("\n--- Final Status ---")
        manager.status()

    finally:
        # Cleanup
        shutil.rmtree(temp_dir)

    print("\n" + "=" * 60)
    print("All tests passed!")


if __name__ == "__main__":
    test_migration_manager()
