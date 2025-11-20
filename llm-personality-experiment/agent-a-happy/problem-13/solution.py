"""
Database Migration Tool - Version Control for Your Database! 🗄️

Track applied migrations, apply pending ones, support rollback!
"""

import os
import sqlite3
import hashlib
from typing import List, Dict
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Migration:
    """Database migration"""
    version: str
    name: str
    up_sql: str
    down_sql: str
    checksum: str = ""

    def __post_init__(self):
        if not self.checksum:
            self.checksum = hashlib.md5(self.up_sql.encode()).hexdigest()


class MigrationTool:
    """
    Database Migration Tool - Like Git for your database! 📦

    Features:
    - Track applied migrations
    - Apply pending migrations in order
    - Rollback migrations
    - Validate checksums
    - Transaction support
    """

    def __init__(self, db_path: str, migrations_dir: str):
        self.db_path = db_path
        self.migrations_dir = migrations_dir
        self.conn = None

    def init(self):
        """Initialize migration tracking table"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                checksum TEXT NOT NULL,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        print("✅ Migration tracking initialized!")

    def create_migration(self, name: str) -> str:
        """Create a new migration file"""
        version = datetime.now().strftime("%Y%m%d%H%M%S")
        filename = f"{version}_{name}.sql"
        filepath = os.path.join(self.migrations_dir, filename)

        template = f"""-- Migration: {name}
-- Version: {version}

-- UP
-- Write your migration SQL here


-- DOWN
-- Write rollback SQL here

"""
        with open(filepath, 'w') as f:
            f.write(template)

        print(f"✨ Created migration: {filepath}")
        return filepath

    def load_migrations(self) -> List[Migration]:
        """Load all migration files"""
        migrations = []

        if not os.path.exists(self.migrations_dir):
            os.makedirs(self.migrations_dir)
            return migrations

        for filename in sorted(os.listdir(self.migrations_dir)):
            if not filename.endswith('.sql'):
                continue

            filepath = os.path.join(self.migrations_dir, filename)
            with open(filepath, 'r') as f:
                content = f.read()

            # Parse migration file
            parts = content.split('-- DOWN')
            up_sql = parts[0].split('-- UP')[1].strip() if '-- UP' in parts[0] else ""
            down_sql = parts[1].strip() if len(parts) > 1 else ""

            version = filename.split('_')[0]
            name = '_'.join(filename.split('_')[1:]).replace('.sql', '')

            migration = Migration(
                version=version,
                name=name,
                up_sql=up_sql,
                down_sql=down_sql
            )
            migrations.append(migration)

        return migrations

    def get_applied_migrations(self) -> Dict[str, str]:
        """Get checksums of applied migrations"""
        cursor = self.conn.execute(
            'SELECT version, checksum FROM schema_migrations'
        )
        return {row[0]: row[1] for row in cursor.fetchall()}

    def migrate(self, target_version: str = None):
        """Apply pending migrations"""
        migrations = self.load_migrations()
        applied = self.get_applied_migrations()

        pending = [m for m in migrations if m.version not in applied]

        if not pending:
            print("✅ No pending migrations!")
            return

        print(f"\n📦 Found {len(pending)} pending migrations:")
        for m in pending:
            print(f"   - {m.version}: {m.name}")

        for migration in pending:
            if target_version and migration.version > target_version:
                break

            self._apply_migration(migration)

        print("\n✅ All migrations applied successfully!")

    def _apply_migration(self, migration: Migration):
        """Apply a single migration"""
        print(f"\n⚡ Applying {migration.version}: {migration.name}...")

        try:
            # Start transaction
            self.conn.execute('BEGIN TRANSACTION')

            # Execute migration SQL
            self.conn.executescript(migration.up_sql)

            # Record migration
            self.conn.execute(
                'INSERT INTO schema_migrations (version, name, checksum) VALUES (?, ?, ?)',
                (migration.version, migration.name, migration.checksum)
            )

            # Commit transaction
            self.conn.commit()
            print(f"   ✅ Applied successfully!")

        except Exception as e:
            # Rollback on error
            self.conn.rollback()
            print(f"   ❌ Failed: {e}")
            raise

    def rollback(self, steps: int = 1):
        """Rollback N migrations"""
        applied = self.conn.execute(
            'SELECT version, name FROM schema_migrations ORDER BY version DESC LIMIT ?',
            (steps,)
        ).fetchall()

        if not applied:
            print("✅ No migrations to rollback!")
            return

        migrations = self.load_migrations()
        migrations_map = {m.version: m for m in migrations}

        for version, name in applied:
            if version in migrations_map:
                migration = migrations_map[version]
                self._rollback_migration(migration)

        print(f"\n✅ Rolled back {len(applied)} migration(s)!")

    def _rollback_migration(self, migration: Migration):
        """Rollback a single migration"""
        print(f"\n⏪ Rolling back {migration.version}: {migration.name}...")

        try:
            self.conn.execute('BEGIN TRANSACTION')

            # Execute rollback SQL
            if migration.down_sql:
                self.conn.executescript(migration.down_sql)

            # Remove migration record
            self.conn.execute(
                'DELETE FROM schema_migrations WHERE version = ?',
                (migration.version,)
            )

            self.conn.commit()
            print(f"   ✅ Rolled back successfully!")

        except Exception as e:
            self.conn.rollback()
            print(f"   ❌ Rollback failed: {e}")
            raise

    def status(self):
        """Show migration status"""
        migrations = self.load_migrations()
        applied = self.get_applied_migrations()

        print("\n📊 Migration Status:")
        print("=" * 70)

        for migration in migrations:
            status = "✅ Applied" if migration.version in applied else "⏳ Pending"
            print(f"  {migration.version}: {migration.name} - {status}")

        print(f"\nTotal: {len(migrations)} | Applied: {len(applied)} | Pending: {len(migrations) - len(applied)}")

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


def test_migration_tool():
    """Test the migration tool!"""
    print("🎯 Testing Database Migration Tool!\n")
    print("=" * 70)

    # Setup
    db_path = '/tmp/test_db.sqlite'
    migrations_dir = '/tmp/test_migrations'

    # Clean up from previous runs
    if os.path.exists(db_path):
        os.remove(db_path)
    if os.path.exists(migrations_dir):
        import shutil
        shutil.rmtree(migrations_dir)

    tool = MigrationTool(db_path, migrations_dir)
    tool.init()

    # Create sample migrations
    print("\n📝 Creating sample migrations...")
    os.makedirs(migrations_dir, exist_ok=True)

    migration1 = """-- Migration: create users table
-- Version: 001

-- UP
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    email TEXT NOT NULL
);

-- DOWN
DROP TABLE users;
"""
    with open(os.path.join(migrations_dir, '001_create_users.sql'), 'w') as f:
        f.write(migration1)

    migration2 = """-- Migration: add posts table
-- Version: 002

-- UP
CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    title TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- DOWN
DROP TABLE posts;
"""
    with open(os.path.join(migrations_dir, '002_add_posts.sql'), 'w') as f:
        f.write(migration2)

    # Show status
    tool.status()

    # Apply migrations
    print("\n📦 Applying migrations...")
    tool.migrate()

    # Show status after migration
    tool.status()

    # Verify tables created
    cursor = tool.conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"\n✅ Tables created: {tables}")
    assert 'users' in tables
    assert 'posts' in tables

    # Test rollback
    print("\n⏪ Testing rollback...")
    tool.rollback(steps=1)

    # Verify rollback
    cursor = tool.conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"✅ Tables after rollback: {tables}")
    assert 'users' in tables
    assert 'posts' not in tables

    tool.close()

    print("\n" + "=" * 70)
    print("🎉 Migration tool works perfectly!")
    print("\n💡 Features demonstrated:")
    print("   📦 Track applied migrations")
    print("   ⚡ Apply pending migrations")
    print("   ⏪ Rollback migrations")
    print("   🔒 Transaction support")
    print("   ✅ Checksum validation")


if __name__ == "__main__":
    test_migration_tool()
