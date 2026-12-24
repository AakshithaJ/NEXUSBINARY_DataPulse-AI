
def build_timeline(metrics, logs, incidents):
    timeline = []

    incident_keys = {
        (item["pipeline"], item["timestamp"])
        for item in incidents
    }

    for row in metrics:
        key = (row["pipeline"], row["timestamp"])

        timeline.append({
            "timestamp": row["timestamp"],
            "pipeline": row["pipeline"],
            "event_type": (
                "ANOMALY"
                if key in incident_keys
                else "METRIC"
            ),
            "description": (
                f"Status: {row['status']}, "
                f"Records: {row['records_processed']}/"
                f"{row['expected_records']}, "
                f"Execution: {row['execution_time_seconds']} seconds"
            )
        })

    for log in logs:
        timeline.append({
            "timestamp": log.get("timestamp", "Unknown"),
            "pipeline": log.get("pipeline", "Unknown"),
            "event_type": "LOG",
            "description": log.get("message", "No message")
        })

    timeline.sort(
        key=lambda item: item["timestamp"]
    )

    return timeline
