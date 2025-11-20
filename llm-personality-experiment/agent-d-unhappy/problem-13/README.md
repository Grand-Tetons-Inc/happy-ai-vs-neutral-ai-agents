# Problem 13: Database Migration Tool

## Problem Statement
Create database migration tool: track applied migrations, apply pending migrations in order, support rollback, validate migrations, handle transactions, generate templates.

## Key Features

### 1. Migration Tracking
- Dedicated schema_migrations table
- Track version, name, checksum, applied timestamp
- Query applied migrations
- Identify pending migrations

### 2. Apply Migrations
- Apply all pending migrations
- Apply up to specific version
- Sequential execution in version order
- Transaction safety

### 3. Rollback Support
- Rollback last migration
- Rollback to specific version
- Reverse order execution
- Transaction safety

### 4. Validation
- Checksum verification
- Detect modified migrations
- Prevent applying changed migrations
- Data integrity

### 5. Migration Files
- SQL-based migrations
- Up and down sections
- Version-based naming
- Template generation

### 6. Status Reporting
- List all migrations
- Show applied vs pending
- Display apply timestamps
- Summary statistics

## Migration File Format

```sql
-- migration: create users table
-- up:
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);

-- down:
DROP INDEX idx_users_email;
DROP TABLE users;
```

**Naming Convention:**
- Format: `{version}_{name}.sql`
- Example: `001_create_users.sql`
- Version: Zero-padded number (001, 002, 003, ...)
- Name: Snake_case description

## Implementation Design

### Schema Migrations Table
```sql
CREATE TABLE schema_migrations (
    version TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    checksum TEXT NOT NULL,
    applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
)
```

**Purpose:**
- Track which migrations have been applied
- Verify migration integrity with checksums
- Audit trail of schema changes

### Migration Class
```python
@dataclass
class Migration:
    version: str
    name: str
    up_sql: str
    down_sql: Optional[str]
    checksum: str
    applied_at: Optional[datetime]
```

### Migration Manager Workflow

**Apply Migrations:**
1. Validate existing migrations (checksums)
2. Load pending migrations from directory
3. Sort by version
4. For each migration:
   - Begin transaction
   - Execute up SQL
   - Record in schema_migrations
   - Commit transaction
   - Rollback on error

**Rollback:**
1. Identify migrations to rollback
2. Reverse order
3. For each migration:
   - Begin transaction
   - Execute down SQL
   - Remove from schema_migrations
   - Commit transaction
   - Rollback on error

## Checksum Validation

**Purpose:** Detect if applied migrations have been modified

**Algorithm:**
```python
def calculate_checksum(migration):
    content = f"{migration.up_sql}{migration.down_sql}"
    return hashlib.sha256(content.encode()).hexdigest()[:16]
```

**Validation:**
1. Load all migration files
2. For each applied migration:
   - Calculate current checksum
   - Compare with stored checksum
   - Fail if mismatch

**Why Important:**
- Prevents accidental changes to applied migrations
- Ensures database schema consistency
- Detects manual edits

## Transaction Safety

All migration operations wrapped in transactions:

```python
conn = get_connection()
try:
    conn.executescript(migration.up_sql)
    conn.execute("INSERT INTO schema_migrations ...")
    conn.commit()
except Exception as e:
    conn.rollback()
    raise
finally:
    conn.close()
```

**Benefits:**
- Atomic operations
- All-or-nothing application
- Database remains consistent on errors
- Safe to retry failed migrations

## Best Practices

### Writing Migrations

1. **Idempotent when possible:**
   ```sql
   CREATE TABLE IF NOT EXISTS users (...);
   ```

2. **Include down migrations:**
   - Always write rollback SQL
   - Test rollback works
   - Some changes can't be rolled back (data loss)

3. **One logical change per migration:**
   - Don't combine unrelated schema changes
   - Easier to debug
   - Easier to rollback

4. **Test before applying:**
   - Test on development database first
   - Test rollback works
   - Verify data preserved

5. **Avoid destructive operations:**
   - Don't drop columns with data
   - Migrate data before schema changes
   - Use multi-step migrations for risky changes

### Migration Strategy

**For zero-downtime deployments:**
1. **Phase 1:** Add new column (nullable)
2. **Phase 2:** Backfill data
3. **Phase 3:** Add not-null constraint
4. **Phase 4:** Remove old column

**For data migrations:**
```sql
-- up:
ALTER TABLE users ADD COLUMN full_name TEXT;
UPDATE users SET full_name = first_name || ' ' || last_name;

-- down:
ALTER TABLE users DROP COLUMN full_name;
```

### Version Control

- Store migrations in version control
- Never modify applied migrations
- Add new migration to fix issues
- Code review migrations like code

### Team Coordination

- Communicate schema changes
- Avoid conflicting migrations
- Merge migrations carefully
- Test on shared staging database

## Production Considerations

### Backup Before Migrating
```bash
# PostgreSQL
pg_dump database > backup.sql

# MySQL
mysqldump database > backup.sql

# SQLite
cp database.db database.db.backup
```

### Migration Locking
Prevent concurrent migrations:
```sql
SELECT pg_advisory_lock(hashtext('migrations'));
-- Run migrations
SELECT pg_advisory_unlock(hashtext('migrations'));
```

### Long-Running Migrations
- Run during maintenance window
- Monitor progress
- Consider online schema change tools
- Test on production-sized data

### Monitoring
- Log all migration activities
- Alert on failures
- Track migration duration
- Monitor database size changes

## Advanced Features

### Repeatable Migrations
Migrations that can run multiple times:
- Views
- Stored procedures
- Functions
- Triggers

```sql
-- repeatable/V1__create_user_view.sql
CREATE OR REPLACE VIEW active_users AS
SELECT * FROM users WHERE active = true;
```

### Data Migrations
Separate from schema migrations:
```python
# migrations/data/001_populate_users.py
def up(connection):
    connection.execute("""
        INSERT INTO users (username, email)
        SELECT username, email FROM legacy_users
    """)
```

### Migration Dependencies
Track dependencies between migrations:
```sql
-- depends: 001_create_users
ALTER TABLE posts ADD COLUMN user_id INTEGER REFERENCES users(id);
```

### Dry Run Mode
Preview migrations without applying:
```python
def migrate_up_dry_run():
    for migration in pending:
        print(f"Would apply: {migration.version} - {migration.name}")
        print(migration.up_sql)
```

## Tools and Frameworks

### Popular Migration Tools

**Python:**
- Alembic (SQLAlchemy)
- Django Migrations
- Flask-Migrate
- Yoyo

**Node.js:**
- Knex.js
- Sequelize
- TypeORM
- node-pg-migrate

**Ruby:**
- ActiveRecord Migrations (Rails)

**Go:**
- golang-migrate
- goose

**Database-Specific:**
- Flyway (Java, multi-DB)
- Liquibase (XML/JSON/SQL)

## Implementation Notes

The provided solution includes:
- Migration file parsing (up/down sections)
- Checksum validation
- Transaction-safe apply/rollback
- Status reporting
- Template generation
- SQLite implementation (adaptable to other DBs)

For production:
- Support multiple database engines
- Add migration locking
- Implement dry-run mode
- Add migration history
- Support for repeatable migrations
- Better error messages
- Progress reporting for long migrations
- Backup automation
- Migration testing framework
