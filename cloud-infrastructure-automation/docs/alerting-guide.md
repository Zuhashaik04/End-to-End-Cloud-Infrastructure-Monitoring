# Alerting Guide (Prometheus Alert Rules & Alertmanager)

## Configured Alert Rules (`monitoring/prometheus/alerts.yml`)

| Alert Name | Severity | Condition Summary |
| --- | --- | --- |
| `HighCPUUtilization` | `warning` | Host CPU > 80% for 2m |
| `HighMemoryUtilization` | `critical` | Host memory > 85% for 2m |
| `HighDiskUtilization` | `warning` | Root disk > 85% for 5m |
| `NodeExporterUnavailable` | `critical` | `up{job="node-exporter"} == 0` for 1m |
| `ApplicationUnavailable` | `critical` | `up{job="flask-app"} == 0` or `app_health_status == 0` for 1m |
| `HighApplicationLatency` | `warning` | p95 HTTP latency > 0.5s for 2m |
| `KubernetesPodRestarting` | `warning` | Container restarts > 0 in 15m |
| `KubernetesPodUnavailable` | `critical` | Pod ready condition == 0 for 2m |

## Alertmanager Routing (`monitoring/alertmanager/alertmanager.yml`)
- **Grouping:** `alertname`, `severity`, `component`
- **Group Wait / Interval / Repeat:** `30s` / `5m` / `2h` (faster `15s` group wait and `1h` repeat for `critical`)
- **Inhibition:** Suppresses duplicate `warning` alerts when a matching `critical` alert is firing for the same `alertname` and `instance`.

## Enabling Real Email Notifications Securely
`alertmanager.yml` ships with safe localhost defaults so the stack boots without real SMTP credentials. To configure real email notifications without committing secrets:
1. Populate `SMTP_SMARTHOST`, `SMTP_FROM`, `SMTP_AUTH_USERNAME`, `SMTP_AUTH_PASSWORD`, and `ALERT_EMAIL_TO` in your local `.env` (gitignored).
2. Render the template using `envsubst`:
   ```bash
   set -a && source .env && set +a
   envsubst < monitoring/alertmanager/alertmanager.yml.template > monitoring/alertmanager/alertmanager.yml
   docker compose restart alertmanager
   ```
3. Never commit the rendered `alertmanager.yml` containing real SMTP passwords.
