
import csv
import json
import os
from datetime import datetime

from agents.anomaly_detector import detect_anomalies
from agents.investigation import investigate_incidents
from agents.root_cause import diagnose_root_cause
from agents.timeline import build_timeline
from agents.dependency import analyze_dependencies


METRICS_FILE = "data/metrics.csv"
LOGS_FILE = "data/logs.json"
DEPENDENCIES_FILE = "data/dependencies.json"
REPORT_FILE = "reports/incident_report.json"


def load_data():
    print("\n[1] OBSERVING DATA SOURCES...")

    with open(METRICS_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("Metrics CSV has no header.")

        reader.fieldnames = [
            name.strip().lower() for name in reader.fieldnames
        ]

        required = {
            "timestamp",
            "pipeline",
            "records_processed",
            "expected_records",
            "execution_time_seconds",
            "expected_execution_time_seconds",
            "status"
        }

        missing = required - set(reader.fieldnames)

        if missing:
            raise ValueError(f"Missing CSV columns: {sorted(missing)}")

        metrics = []

        for row in reader:
            cleaned = {
                key.strip().lower(): value.strip() if value else ""
                for key, value in row.items()
                if key is not None
            }
            metrics.append(cleaned)

    with open(LOGS_FILE, "r", encoding="utf-8-sig") as file:
        logs = json.load(file)

    with open(DEPENDENCIES_FILE, "r", encoding="utf-8-sig") as file:
        dependency_data = json.load(file)

    if not isinstance(logs, list):
        raise ValueError("logs.json must contain a JSON list.")

    print("Metrics loaded:", len(metrics))
    print("Logs loaded:", len(logs))

    return metrics, logs, dependency_data


def save_report(report):
    os.makedirs("reports", exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\nReport saved:", REPORT_FILE)


def display_results(diagnoses, timeline, impacts):
    print("\n" + "=" * 55)
    print("             DATAPULSE AI RESULTS")
    print("=" * 55)

    print("\nTotal incidents:", len(diagnoses))

    for item in diagnoses:
        print("\nPipeline:", item["pipeline"])
        print("Severity:", item["severity"])
        print("Anomaly:", ", ".join(
            signal["type"] for signal in item["signals"]
        ))
        print("Root cause:", item["root_cause"])
        print("Failure domain:", item["failure_domain"])
        print("Confidence:", f"{item['confidence'] * 100:.0f}%")
        print("Evidence logs:", item["evidence_count"])

    print("\n" + "-" * 55)
    print("DEPENDENCY IMPACT")
    print("-" * 55)

    for impact in impacts:
        print("\nPipeline:", impact["pipeline"])
        print(
            "Potentially affected:",
            impact["potentially_affected_pipelines"]
        )

    print("\n" + "-" * 55)
    print("INCIDENT TIMELINE")
    print("-" * 55)

    for event in timeline:
        print(
            f"{event['timestamp']} | "
            f"{event['pipeline']} | "
            f"{event['event_type']} | "
            f"{event['description']}"
        )

    print("\n" + "=" * 55)


def main():
    print("\n" + "=" * 55)
    print("                 DATAPULSE AI")
    print("          INCIDENT INTELLIGENCE SYSTEM")
    print("=" * 55)

    try:
        metrics, logs, dependency_data = load_data()

        print("\n[2] DETECTING ANOMALIES...")
        incidents = detect_anomalies(metrics)
        print("Incidents detected:", len(incidents))

        print("\n[3] INVESTIGATING LOGS...")
        findings = investigate_incidents(incidents, logs)

        print("\n[4] DIAGNOSING ROOT CAUSES...")
        diagnoses = diagnose_root_cause(findings)

        print("\n[5] RECONSTRUCTING TIMELINE...")
        timeline = build_timeline(metrics, logs, incidents)

        print("Timeline events:", len(timeline))

        print("\n[6] ANALYZING PIPELINE DEPENDENCIES...")
        impacts = analyze_dependencies(incidents, dependency_data)

        print("\n[7] GENERATING INCIDENT REPORT...")

        report = {
            "system": "DataPulse AI",
            "report_type": "Incident Intelligence Report",
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "total_metrics": len(metrics),
            "total_logs": len(logs),
            "total_incidents": len(diagnoses),
            "incidents": diagnoses,
            "timeline": timeline,
            "dependency_impact": impacts
        }

        save_report(report)
        display_results(diagnoses, timeline, impacts)

        print("\nExecution completed successfully.")

    except FileNotFoundError as error:
        print("\nFILE ERROR:", error)
        print("Check that all required files exist in the project folders.")

    except (ValueError, json.JSONDecodeError) as error:
        print("\nDATA ERROR:", error)

    except Exception as error:
        print("\nUNEXPECTED ERROR:", error)


if __name__ == "__main__":
    main()
