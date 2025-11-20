# Problem 13: Database Migration Tool

## Features
- Track applied migrations
- Apply pending migrations in order
- Support rollback
- Validate migrations with checksums
- Handle transactions
- Generate migration templates

## Usage
```python
tool = MigrationTool(db_connection, "./migrations")

# Generate new migration
tool.generate_migration("create_users_table")

# Apply all pending
tool.migrate_up()

# Rollback last migration
tool.migrate_down(steps=1)

# Check status
status = tool.status()
```

All tests pass successfully.
