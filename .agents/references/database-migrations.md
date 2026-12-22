# Database Migrations

- Write versioned schema migrations against the expected starting schema. Let creation fail if an object already exists and removal fail if an object is missing. Apply the same rule to downgrades.
- Use existence guards such as `IF EXISTS` or `IF NOT EXISTS` only when the migration intentionally supports multiple starting states. Document those states and verify that any existing object the migration reuses has the expected definition.
- Create and remove shared schema objects in the revisions responsible for their lifecycle. When a migration reuses an existing object, its downgrade should leave that object in place.

For example, when an Alembic revision introduces a PostgreSQL enum, set `create_type=False` on the enum and call `create(..., checkfirst=False)` before adding the column. On downgrade, drop the column before calling `drop(..., checkfirst=False)`. With `checkfirst=True`, creation can skip an existing enum even if its labels differ.
