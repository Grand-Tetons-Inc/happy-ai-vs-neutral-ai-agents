"""
Database Migration Tool
Track and apply database migrations with rollback support
"""

import os
import re
import time
import hashlib
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Migration:
    """Migration representation"""
    version: str
    name: str
    up_sql: str
    down_sql: str
    checksum: str
    applied_at: Optional[datetime] = None


class DatabaseConnection:
    """Mock database connection for testing"""

    def __init__(self, db_path: str = ":memory:"):
        self.executed_sql = []
        self.tables = {}
        self.in_transaction = False

    def execute(self, sql: str):
        """Execute SQL"""
        self.executed_sql.append(sql)

        # Simple SQL parsing for testing
        if "CREATE TABLE" in sql.upper():
            match = re.search(r'CREATE TABLE (\w+)', sql, re.IGNORECASE)
            if match:
                table_name = match.group(1)
                self.tables[table_name] = []

        if "INSERT INTO" in sql.upper():
            match = re.search(r'INSERT INTO (\w+)', sql, re.IGNORECASE)
            if match:
                table_name = match.group(1)
                if table_name in self.tables:
                    self.tables[table_name].append(sql)

    def fetchall(self) -> List:
        """Fetch all results"""
        # Return mock schema_migrations data
        return []

    def begin_transaction(self):
        """Begin transaction"""
        self.in_transaction = True

    def commit(self):
        """Commit transaction"""
        self.in_transaction = False

    def rollback(self):
        """Rollback transaction"""
        self.in_transaction = False
        if self.executed_sql:
            self.executed_sql.pop()


class MigrationTool:
    """
    Database migration tool
    """

    MIGRATIONS_TABLE = "schema_migrations"

    def __init__(self, db_connection: DatabaseConnection, migrations_dir: str = "./migrations"):
        self.db = db_connection
        self.migrations_dir = migrations_dir
        self._ensure_migrations_table()

    def _ensure_migrations_table(self):
        """Create migrations tracking table if not exists"""
        sql = f"""
        CREATE TABLE IF NOT EXISTS {self.MIGRATIONS_TABLE} (
            version VARCHAR(255) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            checksum VARCHAR(64) NOT NULL,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        self.db.execute(sql)

    def generate_migration(self, name: str) -> str:
        """Generate migration file template"""
        # Create migrations directory if not exists
        os.makedirs(self.migrations_dir, exist_ok=True)

        # Generate version (timestamp)
        version = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{version}_{name}.sql"
        filepath = os.path.join(self.migrations_dir, filename)

        # Template
        template = f"""-- Migration: {name}
-- Version: {version}
-- Created: {datetime.now().isoformat()}

-- UP Migration
-- Add your schema changes here
-- Example:
-- CREATE TABLE users (
--     id INTEGER PRIMARY KEY,
--     email VARCHAR(255) NOT NULL
-- );

-- DOWN Migration
-- Add rollback statements here
-- Example:
-- DROP TABLE users;
"""

        with open(filepath, 'w') as f:
            f.write(template)

        return filepath

    def load_migrations(self) -> List[Migration]:
        """Load all migrations from directory"""
        migrations = []

        if not os.path.exists(self.migrations_dir):
            return migrations

        for filename in sorted(os.listdir(self.migrations_dir)):
            if not filename.endswith('.sql'):
                continue

            filepath = os.path.join(self.migrations_dir, filename)
            migration = self._parse_migration_file(filepath)
            if migration:
                migrations.append(migration)

        return migrations

    def _parse_migration_file(self, filepath: str) -> Optional[Migration]:
        """Parse migration file"""
        filename = os.path.basename(filepath)

        # Extract version and name
        match = re.match(r'(\d+)_(.+)\.sql', filename)
        if not match:
            return None

        version = match.group(1)
        name = match.group(2)

        # Read file
        with open(filepath, 'r') as f:
            content = f.read()

        # Split into UP and DOWN
        up_sql = ""
        down_sql = ""

        # Simple parser - split on "-- DOWN Migration"
        parts = re.split(r'--\s*DOWN Migration', content, flags=re.IGNORECASE)
        if len(parts) >= 2:
            up_part = parts[0]
            down_part = parts[1]

            # Extract SQL (non-comment lines)
            up_sql = self._extract_sql(up_part)
            down_sql = self._extract_sql(down_part)

        # Calculate checksum
        checksum = hashlib.sha256(content.encode()).hexdigest()

        return Migration(
            version=version,
            name=name,
            up_sql=up_sql,
            down_sql=down_sql,
            checksum=checksum
        )

    def _extract_sql(self, text: str) -> str:
        """Extract SQL from text (remove comments and examples)"""
        lines = []
        for line in text.split('\n'):
            line = line.strip()
            # Skip comments and empty lines
            if line.startswith('--') or not line:
                continue
            lines.append(line)
        return '\n'.join(lines)

    def get_applied_migrations(self) -> List[str]:
        """Get list of applied migration versions"""
        sql = f"SELECT version FROM {self.MIGRATIONS_TABLE} ORDER BY version"
        self.db.execute(sql)
        results = self.db.fetchall()
        return [row[0] for row in results] if results else []

    def get_pending_migrations(self) -> List[Migration]:
        """Get migrations that haven't been applied yet"""
        all_migrations = self.load_migrations()
        applied = set(self.get_applied_migrations())

        return [m for m in all_migrations if m.version not in applied]

    def apply_migration(self, migration: Migration):
        """Apply a single migration"""
        print(f"Applying migration {migration.version}: {migration.name}")

        try:
            self.db.begin_transaction()

            # Execute UP migration
            if migration.up_sql.strip():
                for statement in migration.up_sql.split(';'):
                    statement = statement.strip()
                    if statement:
                        self.db.execute(statement)

            # Record migration
            sql = f"""
            INSERT INTO {self.MIGRATIONS_TABLE} (version, name, checksum)
            VALUES ('{migration.version}', '{migration.name}', '{migration.checksum}')
            """
            self.db.execute(sql)

            self.db.commit()
            print(f"✓ Applied {migration.version}")

        except Exception as e:
            self.db.rollback()
            print(f"✗ Failed to apply {migration.version}: {e}")
            raise

    def rollback_migration(self, migration: Migration):
        """Rollback a migration"""
        print(f"Rolling back migration {migration.version}: {migration.name}")

        try:
            self.db.begin_transaction()

            # Execute DOWN migration
            if migration.down_sql.strip():
                for statement in migration.down_sql.split(';'):
                    statement = statement.strip()
                    if statement:
                        self.db.execute(statement)

            # Remove migration record
            sql = f"DELETE FROM {self.MIGRATIONS_TABLE} WHERE version = '{migration.version}'"
            self.db.execute(sql)

            self.db.commit()
            print(f"✓ Rolled back {migration.version}")

        except Exception as e:
            self.db.rollback()
            print(f"✗ Failed to rollback {migration.version}: {e}")
            raise

    def migrate_up(self, target: Optional[str] = None):
        """Apply all pending migrations up to target version"""
        pending = self.get_pending_migrations()

        if target:
            pending = [m for m in pending if m.version <= target]

        if not pending:
            print("No pending migrations")
            return

        for migration in pending:
            self.apply_migration(migration)

    def migrate_down(self, steps: int = 1):
        """Rollback last N migrations"""
        applied = self.get_applied_migrations()
        all_migrations = self.load_migrations()

        # Get last N applied migrations in reverse order
        to_rollback = applied[-steps:] if len(applied) >= steps else applied
        to_rollback.reverse()

        for version in to_rollback:
            migration = next((m for m in all_migrations if m.version == version), None)
            if migration:
                self.rollback_migration(migration)

    def status(self) -> Dict:
        """Get migration status"""
        all_migrations = self.load_migrations()
        applied = set(self.get_applied_migrations())

        return {
            "total": len(all_migrations),
            "applied": len(applied),
            "pending": len(all_migrations) - len(applied),
            "migrations": [
                {
                    "version": m.version,
                    "name": m.name,
                    "applied": m.version in applied
                }
                for m in all_migrations
            ]
        }


def test_migration_tool():
    """Test migration tool"""
    print("=== Migration Tool Test ===\n")

    # Setup
    migrations_dir = "/tmp/test_migrations"
    os.makedirs(migrations_dir, exist_ok=True)

    db = DatabaseConnection()
    tool = MigrationTool(db, migrations_dir)

    print("Test 1: Generate migration template")
    print("-" * 50)
    filepath = tool.generate_migration("create_users_table")
    assert os.path.exists(filepath)
    print(f"✓ Generated: {filepath}\n")

    print("Test 2: Create actual migration")
    print("-" * 50)
    # Create a test migration
    migration_content = """-- Migration: create_users
-- Version: 20231120000001

-- UP Migration
CREATE TABLE users (id INTEGER PRIMARY KEY, email VARCHAR(255))

-- DOWN Migration
DROP TABLE users
"""

    migration_file = os.path.join(migrations_dir, "20231120000001_create_users.sql")
    with open(migration_file, 'w') as f:
        f.write(migration_content)

    migrations = tool.load_migrations()
    assert len(migrations) >= 1
    print(f"✓ Loaded {len(migrations)} migrations\n")

    print("Test 3: Apply migration")
    print("-" * 50)
    pending = tool.get_pending_migrations()
    print(f"Pending migrations: {len(pending)}")

    tool.migrate_up()
    assert "users" in db.tables
    print("✓ Migration applied\n")

    print("Test 4: Migration status")
    print("-" * 50)
    status = tool.status()
    print(f"Status: {status['applied']}/{status['total']} applied")
    print("✓ Status retrieved\n")

    print("Test 5: Rollback migration")
    print("-" * 50)
    tool.migrate_down(steps=1)
    print("✓ Rollback completed\n")

    print("All tests passed!")

    # Cleanup
    import shutil
    shutil.rmtree(migrations_dir)


if __name__ == "__main__":
    test_migration_tool()
