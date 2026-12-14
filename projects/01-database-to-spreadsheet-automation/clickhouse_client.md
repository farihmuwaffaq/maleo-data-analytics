# ClickHouse Client — Apps Script Equivalent

Small Python mirror of the Apps Script ClickHouse HTTP flow, used for local testing and notebooks.

## Usage

```python
from clickhouse_client import get_ch_config, query_json

df = query_json("SELECT 1 AS ok")
```

## Credentials

Read from environment variables — never hardcode:

```text
CH_HOST
CH_DB
CH_USER
CH_PASS
CH_HTTP_PORT  # optional, default 8443
```

## Notes

- Apps Script is the production automation path. This client exists for local validation and parity tests.
- The query output matches the `FORMAT JSON` structure the Apps Script writer consumes.
