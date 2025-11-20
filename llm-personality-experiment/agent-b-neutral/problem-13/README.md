# Problem 13: Database Migration Tool

## Problem Description
Create database migration tool: track applied migrations, apply pending migrations in order, support rollback, validate migrations, handle transactions, generate templates.

## Features

### 1. Migration Tracking
- Schema migrations table
- Version control
- Checksum validation
- Application timestamps

### 2. Migration Application
- Apply pending migrations in order
- Target version support
- Transaction-wrapped execution
- Error handling and rollback

### 3. Rollback Support
- Step-based rollback
- DOWN migration execution
- Tracking table cleanup

### 4. Validation
- Checksum verification
- Detects modified migrations
- Integrity checking

### 5. Template Generation
- Automatic filename generation
- Version timestamps
- UP/DOWN structure
- SQL template

## Migration File Format
```sql
-- Migration: name
-- @up
CREATE TABLE ...;

-- @down
DROP TABLE ...;
```

## Implementation Details

### Version Numbering
- Timestamp-based: YYYYMMDDHHMMSS
- Ensures chronological ordering
- Globally unique

### Transaction Handling
- Each migration in separate transaction
- Atomic application
- Rollback on error

### Checksum Calculation
- SHA256 of entire file content
- Detects modifications
- Ensures integrity

## Complexity
- Apply migrations: O(n) where n = number of pending migrations
- Rollback: O(n) where n = steps
- Validation: O(n) where n = total migrations

## Use Cases
- Database schema versioning
- Deployment automation
- Environment synchronization
- Rollback capabilities
