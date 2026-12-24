
def detect_anomalies(metrics):
    incidents = []

    for row in metrics:
        try:
            pipeline = row["pipeline"]
            timestamp = row["timestamp"]

            actual_records = float(row["records_processed"])
            expected_records = float(row["expected_records"])
            actual_time = float(row["execution_time_seconds"])
            expected_time = float(row["expected_execution_time_seconds"])

            status = row["status"].strip().lower()

        except (KeyError, ValueError, TypeError):
            continue

        signals = []

        # A failed status is always treated as a genuine signal.
        if status == "failed":
            signals.append({
                "type": "pipeline_failure",
                "description": "Pipeline execution reported failure",
                "severity": "CRITICAL"
            })

        # Ignore volume comparisons if expected volume is zero.
        elif expected_records > 0:
            volume_ratio = actual_records / expected_records

            if volume_ratio < 0.7:
                signals.append({
                    "type": "volume_drop",
                    "description": "Processed record count is below 70% of expected volume",
                    "severity": "HIGH" if volume_ratio > 0 else "CRITICAL"
                })

            elif volume_ratio > 1.5:
                signals.append({
                    "type": "volume_spike",
                    "description": "Processed record count is above 150% of expected volume",
                    "severity": "MEDIUM"
                })

        # Ignore latency comparisons if expected time is zero.
        if expected_time > 0 and actual_time > expected_time * 2:
            signals.append({
                "type": "execution_delay",
                "description": "Execution time is more than twice the expected time",
                "severity": "HIGH"
            })

        # A row without significant signals is not an incident.
        if not signals:
            continue

        # Keep all signals for one metric row in one incident.
        incidents.append({
            "incident_id": f"{pipeline}_{timestamp}",
            "pipeline": pipeline,
            "timestamp": timestamp,
            "status": status,
            "actual_records": actual_records,
            "expected_records": expected_records,
            "actual_execution_time": actual_time,
            "expected_execution_time": expected_time,
            "signals": signals,
            "severity": max(
                [signal["severity"] for signal in signals],
                key=lambda level: {
                    "LOW": 1,
                    "MEDIUM": 2,
                    "HIGH": 3,
                    "CRITICAL": 4
                }[level]
            )
        })

    return incidents
