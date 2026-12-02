---
id: pack-databases
name: Databases, Migrations & Caching Pack
tier: pack
description: Zero-downtime SQL migrations, Postgres/MySQL indexing, Prisma/ORM hygiene, Redis caching, and ClickHouse analytics.
triggers: [database, sql, postgres, mysql, prisma, migration, redis, clickhouse, cache]
---

# Databases, Migrations & Caching Pack

## When to Use
Schema design, SQL migrations, query tuning, ORM changes, Redis caching, or ClickHouse analytics.

## Core Practices
- **Zero-Downtime Migrations:** Expand-and-contract—add nullable/defaulted columns first, backfill in small batches, switch readers/writers, drop legacy columns last. Set `lock_timeout` and `statement_timeout`; use `CREATE INDEX CONCURRENTLY` in Postgres.
- **ORM / Prisma Hygiene:** Use `prisma migrate deploy` (never `migrate dev`) in CI/prod; inspect generated SQL before shipping; enforce `NOT NULL`, foreign keys, and unique constraints in the DB.
- **OLTP Tuning & Transactions:** Inspect `EXPLAIN (ANALYZE, BUFFERS)` before adding indexes; eliminate N+1 queries; keep transactions short and lock rows in deterministic order to avoid deadlocks.
- **ClickHouse Analytics:** Align `ORDER BY` (primary sort key) with most selective filter columns; keep partition keys coarse (e.g., month); batch large inserts (avoid tiny single-row inserts and frequent `ALTER UPDATE/DELETE` mutations).
- **Caching (Redis / Content-Hash):** Explicit TTLs, stampede protection, deterministic invalidation keys, and tenant/user-scoped keys (never leak private data globally).

## Anti-Patterns
- Full-table locks on hot prod tables, unbounded `SELECT *`, `OFFSET` pagination on millions of rows, unindexed foreign keys.

## Verification & Stop When
Migration applies cleanly forward (and rollback plan verified), `EXPLAIN` confirms index use, and integration tests pass.
