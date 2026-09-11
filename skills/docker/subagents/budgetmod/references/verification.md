# Budget Modification Verification

Select checks based on the requested scope. Do not run destructive tests against live budget data.

## Source Checks

- Render Compose configuration with `docker compose config`.
- Review the exact source diff, especially when scope is restricted.
- Search for stale constants, handlers, selectors, API routes, or old behavior after a refactor.
- Validate inline JavaScript syntax with an available local runtime. Announce before downloading a test image.
- Build the ASP.NET project or Docker image and require zero compile errors.

## Frontend Checks

- Confirm the requested markup and JavaScript are present in the built page.
- Check narrow and wide layouts when layout changed.
- Check keyboard focus, labels, Escape handling, touch targets, safe areas, and scroll behavior when controls changed.
- Check standards-based behavior for Chromium, Firefox fallbacks, and WebKit/iOS viewports using available browser tests.
- Verify autosave and before-unload protection when state-editing code changed.
- Do not submit changes to real budgets merely to test the interface.

## API and Schema Checks

For API or schema changes:

1. Build a separate test image tag.
2. Start an ephemeral PostgreSQL container without a named persistent volume.
3. Seed representative legacy data.
4. Start the test app on a non-production loopback port.
5. Verify migration counts, legacy retention, validation failures, and JSON round trips.
6. Stop the temporary containers after the test.
7. Leave production data untouched until the tested app is deployed.

Never delete or replace the production database volume.

## Deployment Checks

Build before the approval boundary when possible so the existing app remains online. Before deployment, name:

- `budget-app` as the only recreate target for app-only changes;
- the unchanged `budget-db` service and `budget-docker_budget-db-data` volume;
- the unchanged `8082:5000` mapping;
- the expected few seconds of interruption.

After approval, prefer:

```text
docker compose up -d --no-deps budget-app
```

Run it only from the verified Compose working directory.

## Post-Deployment Checks

- Confirm `budget-app` runs on the newly built image with zero restarts.
- Confirm `budget-db` remains healthy and was not recreated.
- Confirm port `8082` still maps to container port `5000`.
- Confirm recent app logs show Kestrel started with no immediate exception.
- Require HTTP 200 from `/` and `/api/persons` without printing the API body.
- Confirm the served page contains the requested implementation and excludes removed behavior.
- Use aggregate counts instead of personal records for database verification where possible.

If verification fails, keep the database and volume intact and use the retained previous image digest or announced rollback tag.
