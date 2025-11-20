"""
Database Migration Tool
Track applied migrations, apply pending migrations in order,
support rollback, validate migrations, handle transactions, generate templates.
"""

import os
import hashlib
import json
import sqlite3
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class Migration:
    """Migration representation"""
    version: str
    name: str
    up_sql: str
    down_sql: str
    checksum: str
    applied_at: Optional[datetime] = None


class MigrationTool:
    """
    Database migration tool with version control.
    Tracks and applies database schema changes.
    """

    def __init__(self, db_path: str, migrations_dir: str):
        """
        Args:
            db_path: Path to SQLite database
            migrations_dir: Directory containing migration files
        """
        self.db_path = db_path
        self.migrations_dir = Path(migrations_dir)
        self.conn = None

        # Ensure migrations directory exists
        self.migrations_dir.mkdir(parents=True, exist_ok=True)

    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema_table()

    def disconnect(self):
        """Disconnect from database"""
        if self.conn:
            self.conn.close()
            self.conn = None

    def _init_schema_table(self):
        """Initialize schema migrations tracking table"""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                checksum TEXT NOT NULL,
                applied_at TIMESTAMP NOT NULL
            )
        """)
        self.conn.commit()

    def _calculate_checksum(self, content: str) -> str:
        """Calculate migration checksum"""
        return hashlib.sha256(content.encode()).hexdigest()

    def generate_migration(self, name: str) -> str:
        """
        Generate migration file template.

        Args:
            name: Migration name (e.g., "create_users_table")

        Returns:
            Path to generated migration file
        """
        # Generate version number from timestamp
        version = datetime.now().strftime("%Y%m%d%H%M%S")

        # Create migration filename
        filename = f"{version}_{name}.sql"
        filepath = self.migrations_dir / filename

        # Generate template
        template = f"""-- Migration: {name}
-- Created: {datetime.now().isoformat()}

-- UP Migration
-- @up

CREATE TABLE example (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

-- DOWN Migration
-- @down

DROP TABLE example;
"""

        with open(filepath, 'w') as f:
            f.write(template)

        return str(filepath)

    def _parse_migration_file(self, filepath: Path) -> Migration:
        """Parse migration file into Migration object"""
        with open(filepath, 'r') as f:
            content = f.read()

        # Extract version and name from filename
        # Format: YYYYMMDDHHMMSS_migration_name.sql
        filename = filepath.stem
        parts = filename.split('_', 1)
        version = parts[0]
        name = parts[1] if len(parts) > 1 else filename

        # Split into up and down migrations
        up_sql = ""
        down_sql = ""

        current_section = None
        for line in content.split('\n'):
            if line.strip() == "-- @up":
                current_section = "up"
                continue
            elif line.strip() == "-- @down":
                current_section = "down"
                continue

            if current_section == "up":
                up_sql += line + "\n"
            elif current_section == "down":
                down_sql += line + "\n"

        checksum = self._calculate_checksum(content)

        return Migration(
            version=version,
            name=name,
            up_sql=up_sql.strip(),
            down_sql=down_sql.strip(),
            checksum=checksum
        )

    def get_pending_migrations(self) -> List[Migration]:
        """Get list of pending migrations"""
        # Get applied migrations
        cursor = self.conn.execute("SELECT version FROM schema_migrations")
        applied = {row['version'] for row in cursor.fetchall()}

        # Get all migration files
        migration_files = sorted(self.migrations_dir.glob("*.sql"))

        # Filter pending migrations
        pending = []
        for filepath in migration_files:
            migration = self._parse_migration_file(filepath)
            if migration.version not in applied:
                pending.append(migration)

        return sorted(pending, key=lambda m: m.version)

    def get_applied_migrations(self) -> List[Migration]:
        """Get list of applied migrations"""
        cursor = self.conn.execute("""
            SELECT version, name, checksum, applied_at
            FROM schema_migrations
            ORDER BY version
        """)

        migrations = []
        for row in cursor.fetchall():
            migration = Migration(
                version=row['version'],
                name=row['name'],
                up_sql="",
                down_sql="",
                checksum=row['checksum'],
                applied_at=datetime.fromisoformat(row['applied_at'])
            )
            migrations.append(migration)

        return migrations

    def validate_migrations(self) -> List[Dict]:
        """Validate migration checksums"""
        issues = []

        applied = {m.version: m for m in self.get_applied_migrations()}
        migration_files = sorted(self.migrations_dir.glob("*.sql"))

        for filepath in migration_files:
            migration = self._parse_migration_file(filepath)

            if migration.version in applied:
                if migration.checksum != applied[migration.version].checksum:
                    issues.append({
                        "version": migration.version,
                        "issue": "checksum_mismatch",
                        "message": "Migration file has been modified after application"
                    })

        return issues

    def migrate_up(self, target_version: Optional[str] = None) -> int:
        """
        Apply pending migrations.

        Args:
            target_version: Stop at this version (None = apply all)

        Returns:
            Number of migrations applied
        """
        pending = self.get_pending_migrations()

        if target_version:
            pending = [m for m in pending if m.version <= target_version]

        applied_count = 0

        for migration in pending:
            try:
                # Execute migration in transaction
                self.conn.execute("BEGIN TRANSACTION")

                # Execute UP migration
                self.conn.executescript(migration.up_sql)

                # Record migration
                self.conn.execute("""
                    INSERT INTO schema_migrations (version, name, checksum, applied_at)
                    VALUES (?, ?, ?, ?)
                """, (migration.version, migration.name, migration.checksum,
                      datetime.now().isoformat()))

                self.conn.commit()
                applied_count += 1

                print(f"Applied migration: {migration.version}_{migration.name}")

            except Exception as e:
                self.conn.rollback()
                print(f"Failed to apply migration {migration.version}: {e}")
                raise

        return applied_count

    def migrate_down(self, steps: int = 1) -> int:
        """
        Rollback migrations.

        Args:
            steps: Number of migrations to rollback

        Returns:
            Number of migrations rolled back
        """
        applied = self.get_applied_migrations()

        if not applied:
            return 0

        # Get migrations to rollback (most recent first)
        to_rollback = applied[-steps:]

        rolled_back = 0

        for migration in reversed(to_rollback):
            # Find migration file to get down SQL
            filename = f"{migration.version}_{migration.name}.sql"
            filepath = self.migrations_dir / filename

            if not filepath.exists():
                print(f"Warning: Migration file not found: {filename}")
                continue

            migration_full = self._parse_migration_file(filepath)

            try:
                self.conn.execute("BEGIN TRANSACTION")

                # Execute DOWN migration
                self.conn.executescript(migration_full.down_sql)

                # Remove from migrations table
                self.conn.execute(
                    "DELETE FROM schema_migrations WHERE version = ?",
                    (migration.version,)
                )

                self.conn.commit()
                rolled_back += 1

                print(f"Rolled back migration: {migration.version}_{migration.name}")

            except Exception as e:
                self.conn.rollback()
                print(f"Failed to rollback migration {migration.version}: {e}")
                raise

        return rolled_back


def test_migration_tool():
    """Test migration tool"""
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        print("Test 1: Initialize migration tool")
        db_path = os.path.join(tmpdir, "test.db")
        migrations_dir = os.path.join(tmpdir, "migrations")

        tool = MigrationTool(db_path, migrations_dir)
        tool.connect()
        print("✓ Test 1 passed: Tool initialized")

        print("\nTest 2: Generate migration")
        migration_path = tool.generate_migration("create_users")
        assert os.path.exists(migration_path)
        print(f"✓ Test 2 passed: Generated {os.path.basename(migration_path)}")

        print("\nTest 3: Create and apply migration")
        # Create a real migration
        version = "20250101000000"
        filepath = Path(migrations_dir) / f"{version}_create_products.sql"
        migration_content = """-- Migration: create_products
-- @up
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price REAL
);

-- @down
DROP TABLE products;
"""
        with open(filepath, 'w') as f:
            f.write(migration_content)

        # Apply migrations
        count = tool.migrate_up()
        assert count >= 1  # At least the products migration, maybe also the generated template
        print(f"✓ Test 3 passed: Applied {count} migration(s)")

        # Verify table exists
        cursor = tool.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='products'"
        )
        assert cursor.fetchone() is not None

        print("\nTest 4: Get applied migrations")
        applied = tool.get_applied_migrations()
        assert len(applied) >= 1
        # Find the products migration
        products_migration = [m for m in applied if m.version == version]
        assert len(products_migration) == 1
        print(f"✓ Test 4 passed: {len(applied)} migration(s) tracked")

        print("\nTest 5: Rollback migration")
        rolled_back = tool.migrate_down(steps=1)
        assert rolled_back == 1
        print("✓ Test 5 passed: Rolled back migration")

        # Verify only the most recent migration was rolled back (products still exists)
        cursor = tool.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='products'"
        )
        assert cursor.fetchone() is not None  # Products table should still exist

        print("\nTest 6: Validate migrations")
        # Reapply
        tool.migrate_up()

        # Validate
        issues = tool.validate_migrations()
        assert len(issues) == 0
        print("✓ Test 6 passed: Migrations validated")

        tool.disconnect()

    print("\nAll tests passed!")


if __name__ == "__main__":
    test_migration_tool()
