
def investigate_incidents(incidents, logs):
    findings = []

    for incident in incidents:
        matching_logs = []

        for log in logs:
            if (
                log.get("pipeline", "").strip().lower()
                == incident["pipeline"].strip().lower()
            ):
                matching_logs.append(log)

        findings.append({
            "incident": incident,
            "evidence": matching_logs,
            "evidence_count": len(matching_logs)
        })

    return findings
