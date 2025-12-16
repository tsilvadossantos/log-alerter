# Log Alerter

Pattern-based log monitoring with configurable severity alerts.

## Quick Start

```bash
python main.py
```

## Configuration

Edit `config.json`:

```json
{
  "log_files": ["/var/log/app.log"],
  "rules": [
    {"name": "error", "pattern": "error|fail", "severity": "critical", "message": "Error found", "max_alerts": 5}
  ],
  "webhook_url": "https://hooks.slack.com/..."
}
```

## Features

- Regex pattern matching
- Severity levels (critical/warning/info)
- Alert deduplication
- Webhook notifications
