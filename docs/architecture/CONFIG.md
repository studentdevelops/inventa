# Configuration

The backend reads configuration from `pydantic-settings`. See
`api/shared/config.py` for the typed schema. Every key documented
here MUST correspond to a real field in that class.

| Variable | Purpose | Default |
|---|---|---|
| `APP_NAME` | Service name | `inventa` |
| `ENVIRONMENT` | `development` \| `staging` \| `production` | `development` |
| `DEBUG` | Enables debug mode | `false` |
| `CORS_ALLOW_ORIGINS` | Comma-separated allowed origins | `*` |
| `DATABASE_URL` | PostgreSQL DSN | (required) |
| `DATABASE_POOL_SIZE` | SQLAlchemy pool size | `10` |
| `DATABASE_ECHO` | SQLAlchemy echo | `false` |
| `REDIS_URL` | Redis DSN | (required) |
| `STORAGE_ENDPOINT` | S3-compatible endpoint | (required) |
| `STORAGE_BUCKET` | Bucket name | (required) |
| `STORAGE_ACCESS_KEY` | Access key | (required) |
| `STORAGE_SECRET_KEY` | Secret key | (required) |
| `QUEUE_BACKEND` | `arq` \| `celery` \| `rq` | `arq` |
| `QUEUE_BROKER_URL` | Queue broker DSN | (required) |
| `JWT_SECRET` | JWT signing secret | (required) |
| `JWT_ACCESS_TTL_SECONDS` | Access token TTL | `900` |
| `JWT_REFRESH_TTL_SECONDS` | Refresh token TTL | `2592000` |
| `MFA_REQUIRED` | Enforce MFA | `false` |
| `PAYMENT_PROVIDER` | `razorpay` \| `stripe` \| `custom` | `razorpay` |
| `PAYMENT_WEBHOOK_SECRET` | Webhook signature secret | (required) |
| `DEFAULT_JURISDICTION_CODE` | Launch jurisdiction | `IN` |
| `COMPLIANCE_PROVIDER` | Compliance adapter id | `custom` |
| `CATALOG_SNAPSHOT_MAX_AGE_SECONDS` | PWA snapshot max age | `86400` |
| `OFFLINE_NEGATIVE_STOCK_CEILING` | POS negative-stock ceiling | `5` |
| `LOG_LEVEL` | Log level | `INFO` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OpenTelemetry endpoint | (empty) |
| `METRICS_NAMESPACE` | Prometheus namespace | `inventa` |
