Blind Charging API Server
===

## Code generation

All of the code in `./generated` is generated from code in `./schema`.

To run code generation, make sure you have the `fastapi-codegen` repo cloned.

**Note** [Joe's fork of the repo](https://github.com/jnu/fastapi-code-generator)
still has a couple more useful features that haven't been merged into upstream branch.

```zsh
# Set this to the path where this repo is checked out.
BCAPI_ROOT=../../comppolicylab/blind-charging-api
uv run python -m fastapi_code_generator -i "$BCAPI_ROOT/app/schema/openapi.yaml" -o "$BCAPI_ROOT/app/server/generated" -r -t "$BCAPI_ROOT/app/schema/templates" -d pydantic_v2.BaseModel -p 3.13
```

### Implementations

Code generation takes care of stubs for the API routes.
To write the implementations,
add corresponding functions in `./handlers`.

## Database

### Driver

Install the MS ODBC Driver 18 for your operating system, for example using these instructions:

https://learn.microsoft.com/en-us/sql/connect/odbc/linux-mac/install-microsoft-odbc-driver-sql-server-macos?view=sql-server-ver16

Driver 18 encrypts connections by default, so a local Docker database (which
uses a self-signed certificate) needs `TrustServerCertificate`:

```toml
[experiments.store]
engine = "mssql"
# ...
extra_params = { TrustServerCertificate = true }
```

Do not set `TrustServerCertificate` when connecting to Azure SQL.

### Start a dev database

You can develop against a MS SQL database running in Docker:

```bash
docker run \
    --platform linux/amd64 \
    --name blind-charging-mssql \
    -e "ACCEPT_EULA=Y" \
    -e "MSSQL_SA_PASSWORD=bc2Password" \
    -p 1433:1433 \
    -d mcr.microsoft.com/mssql/server:2022-latest
```
