# Budget Site Profile

Use this profile to locate the workload quickly. Verify every value against the running containers and Compose labels before relying on it.

## Durable Source

- Working directory: `/home/kryezi-server/OneDrive/Budged Planner/BudgetWebsite/budget-docker`
- Compose file: `docker-compose.yml`
- Image build: `Dockerfile`
- Frontend: `wwwroot/index.html`
- ASP.NET API and database initialization: `Program.cs`
- Project: `BudgetApp.csproj`

## Runtime

- Compose project: `budget-docker`
- Application service/container: `budget-app`
- Application image: `budget-docker-budget-app`
- Published port: host `8082` to container `5000`
- Database service/container: `budget-db`
- Database image family: PostgreSQL 16 Alpine
- Persistent volume: `budget-docker_budget-db-data`
- Compose network: `budget-docker_default`

The app container has no persistent mount. Application changes therefore require changing source, rebuilding the image, and recreating only `budget-app`.

## Current Application Shape

- Single-page responsive frontend with inline CSS and JavaScript.
- ASP.NET 8 minimal API backed by Npgsql.
- Monthly budgets stored in `budget_periods`.
- Legacy rollback data retained in `budgets`.
- Existing functionality includes person/budget tabs, month switching, copy-previous-month, planned-versus-actual amounts, savings/debt goals, autosave, comparison, and an unrestricted categorized icon picker.

## API Surface

- `GET /api/persons`
- `GET /api/periods/{key}`
- `GET /api/budget/{key}?period=YYYY-MM`
- `POST /api/budget/{key}?period=YYYY-MM`
- `POST /api/person/{key}/display-name`
- `DELETE /api/budget/{key}`

Use status-only HTTP checks when payload content is irrelevant. Do not expose returned names or financial JSON in tool output.

## Discovery Checks

Before every change, confirm:

1. `budget-app` and `budget-db` still exist under the expected Compose project.
2. Live labels still identify the source directory above.
3. The port mapping and database volume are unchanged.
4. PostgreSQL is healthy.
5. Recent application logs contain no active regression.
6. The source file has not changed since it was inspected.
