
def diagnose_root_cause(findings):
    diagnoses = []

    patterns = [
        (
            ["connection timeout", "database timeout", "database connection"],
            "Database connection timeout",
            "Database",
            0.90
        ),
        (
            ["file not found", "missing source file"],
            "Missing source file",
            "Data Source",
            0.95
        ),
        (
            ["memory", "out of memory"],
            "Possible memory exhaustion",
            "Infrastructure",
            0.75
        ),
        (
            ["network", "connection refused"],
            "Network connectivity issue",
            "Network",
            0.80
        ),
        (
            ["authentication", "permission denied", "unauthorized"],
            "Authentication or access permission failure",
            "Security / Access",
            0.85
        ),
        (
            ["schema mismatch", "invalid column", "data type"],
            "Possible source data schema mismatch",
            "Data Quality",
            0.80
        )
    ]

    for finding in findings:
        incident = finding["incident"]
        evidence = finding["evidence"]

        root_cause = "Insufficient evidence to determine root cause"
        failure_domain = "Unknown"
        confidence = 0.30
        supporting_evidence = []

        for log in evidence:
            message = log.get("message", "").lower()

            for keywords, cause, domain, score in patterns:
                if any(keyword in message for keyword in keywords):
                    root_cause = cause
                    failure_domain = domain
                    confidence = score
                    supporting_evidence.append(log)
                    break

            if supporting_evidence:
                break

        # If there is no matching log, retain a cautious diagnosis.
        diagnoses.append({
            "incident_id": incident["incident_id"],
            "pipeline": incident["pipeline"],
            "timestamp": incident["timestamp"],
            "severity": incident["severity"],
            "signals": incident["signals"],
            "root_cause": root_cause,
            "failure_domain": failure_domain,
            "confidence": confidence,
            "evidence": supporting_evidence,
            "evidence_count": len(evidence)
        })

    return diagnoses
