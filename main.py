#!/usr/bin/env python3
"""Log Alerter - Watch logs for patterns and trigger alerts."""
import re
import json
import time
import subprocess
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict
from datetime import datetime

@dataclass
class Alert:
    pattern: str
    message: str
    severity: str
    timestamp: str
    log_file: str
    line: str

class LogAlerter:
    def __init__(self, config_path: str = "config.json"):
        with open(config_path) as f:
            self.config = json.load(f)
        self.alerts: list[Alert] = []
        self.pattern_counts: dict = defaultdict(int)

    def scan_file(self, log_path: str) -> list[Alert]:
        alerts = []
        path = Path(log_path)
        if not path.exists():
            return alerts

        with open(path) as f:
            for line in f:
                for rule in self.config["rules"]:
                    if re.search(rule["pattern"], line, re.IGNORECASE):
                        self.pattern_counts[rule["name"]] += 1
                        if self.pattern_counts[rule["name"]] <= rule.get("max_alerts", 10):
                            alerts.append(Alert(
                                pattern=rule["name"],
                                message=rule["message"],
                                severity=rule["severity"],
                                timestamp=datetime.now().isoformat(),
                                log_file=log_path,
                                line=line.strip()[:200]
                            ))
        return alerts

    def scan_all(self) -> list[Alert]:
        self.alerts = []
        for log_path in self.config["log_files"]:
            self.alerts.extend(self.scan_file(log_path))
        return self.alerts

    def send_webhook(self, alert: Alert):
        webhook = self.config.get("webhook_url")
        if webhook:
            payload = json.dumps({"text": f"[{alert.severity}] {alert.message}: {alert.line}"})
            subprocess.run(["curl", "-s", "-X", "POST", "-d", payload, webhook], capture_output=True)

    def print_alerts(self):
        severity_icons = {"critical": "🔴", "warning": "🟡", "info": "🔵"}
        print(f"\n{'='*60}")
        print(f"Log Alert Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        for alert in self.alerts:
            icon = severity_icons.get(alert.severity, "⚪")
            print(f"{icon} [{alert.severity.upper()}] {alert.pattern}")
            print(f"   {alert.line[:80]}...")
        print(f"\nTotal alerts: {len(self.alerts)}")

def main():
    alerter = LogAlerter()
    alerter.scan_all()
    alerter.print_alerts()

if __name__ == "__main__":
    main()
