# Level 3 design: separate leads responsibilities (Target A)

Status: the Target A plan was approved on 2026-12-24. The implementation was already in
the working tree before approval; this document describes the design that is present.

## The problem

The `leads` collection stores both lead-form configuration and submitted lead records.
When request handling, business rules, and database queries are mixed together, it is easy
for one read or update to forget which record kind it should use, whose data it should
access, or whether deleted records should be ignored.

## Approach

Keep the existing API as the entry point and split its internal work into three roles:

1. **HTTP facade — `avatars/leads.py`.** Keep the existing functions, status codes, and
   response shapes. The facade converts results to HTTP responses and delegates work; it
   should not build database filters itself.
2. **Service — `avatars/leads_service.py`.** Put the lead operations and business rules
   here. It checks that a config write is made by the authenticated user, prepares
   timestamps and safe document fields, and asks the repository to read or write data.
3. **Repository — `avatars/leads_repository.py`.** Keep collection access and persistence
   here. Its `_active(user_id, project_id, kind)` filter always scopes a query to the
   requested user, project, and record kind, and excludes soft-deleted records.

For a save, the service verifies the caller before passing the cleaned config to the
repository. The repository updates only an active config. If the previous config was
soft-deleted, it remains untouched and the save creates a new active config. Public
submission behavior and API response contracts remain unchanged.

## Implementation and checks

- `avatars/leads.py` — facade delegates to service/repository.
- `avatars/leads_service.py` — authorization, orchestration, timestamps, and document
  preparation.
- `avatars/leads_repository.py` — shared active-record filter and database operations.
- `tests/test_architecture.py` — covers preservation of deleted configs, active-record
  filtering, and config round-trips.
- `tests/contract/` — existing API contract checks; these must continue to pass.

No schema migration or new framework is required. The repository still uses the existing
collection and the current database interface.

## Migration and rollback

Introduce the repository and service, then delegate from the facade. Check the focused
architecture tests and contract suite at each step. No data migration is needed because
the stored document format does not change. To roll back, revert the facade, service, and
repository changes together; the existing collection and public API remain the integration
boundary.

## Trade-offs

Keeping deleted configs preserves history, but saving after deletion creates a second
document rather than restoring the old one. A save still performs two database operations.
The repository centralizes filters but does not provide a transaction or a concurrent
uniqueness guarantee; the in-memory `FakeCollection` is not a production database.
