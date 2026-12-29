
# DataPulse AI – Incident Intelligence System

## Overview

DataPulse AI is a Python-based incident intelligence prototype designed to monitor data pipeline metrics, detect abnormal behaviour, investigate logs and identify possible root causes.

It generates structured incident reports containing severity, supporting evidence, confidence scores, timelines and potential downstream impact.

## Problem Statement

Data pipelines can experience failures, unexpected changes in data volume and execution delays. Identifying the reason for these incidents manually can take time.

DataPulse AI aims to simplify the initial incident detection and investigation process.

## Features

- Data ingestion from CSV and JSON files
- Rule-based anomaly detection
- Basic false-positive filtering through configurable thresholds
- Pipeline failure detection
- Data volume anomaly detection
- Execution delay detection
- Log investigation and evidence collection
- Root-cause diagnosis
- Severity classification
- Confidence scoring
- Incident timeline reconstruction
- Pipeline dependency impact analysis
- JSON incident report generation

## Architecture

1. Data Ingestion
2. Anomaly Detection
3. Log Investigation
4. Root Cause Diagnosis
5. Timeline Reconstruction
6. Dependency Analysis
7. Incident Report Generation

## Technology Stack

- Python
- CSV and JSON
- Rule-based detection
- Python standard library
- Git and GitHub

## Project Structure

```text
DataPulse-AI/
├── main.py
├── agents/
│   ├── anomaly_detector.py
│   ├── investigation.py
│   ├── root_cause.py
│   ├── timeline.py
│   └── dependency.py
├── data/
│   ├── metrics.csv
│   ├── logs.json
│   └── dependencies.json
├── reports/
├── tests/
│   └── test_detection.py
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
 git clone https://github.com/AakshithaJ/NEXUSBINARY_DataPulse-AI.git
cd NEXUSBINARY_DataPulse-AI
```

Navigate to the project:

```bash
cd NEXUSBINARY_DataPulse-AI
```

Run the application:

```bash
python main.py
```

Run tests:

```bash
python -m unittest discover -s tests -v

```
python -m pip install -r requirements.txt
python main.py
python -m streamlit run app.py
## Output

The system generates:

`reports/incident_report.json`

The report includes detected incidents, root-cause findings, evidence, confidence scores, timelines and dependency impact.

## Current Limitations

- Uses rule-based anomaly detection rather than a trained machine learning model.
- Root-cause diagnosis uses predefined log patterns.
- Uses sample datasets rather than live production infrastructure.
- Dependency relationships are supplied through a JSON configuration.
- Confidence scores are rule-based estimates, not statistically calibrated probabilities.

## Future Enhancements

- Real-time monitoring integrations
- Machine learning-based anomaly detection
- More advanced causal analysis
- Historical incident comparison
- Human-approved remediation recommendations
- Integration with production observability platforms

## Team

NEXUSBINARY
## Team NEXUSBINARY

- Raghavi V
- Aakshitha J
- Rinu Sunsigha

## 🎥 Project Demo

Watch our DataPulse AI live demonstration:

[▶️ Watch the Demo Video]https://youtu.be/z-TZ5oJZ4eE

## PRESENTATION:
https://drive.google.com/drive/folders/1ZV5hdVa9vKrF58oD9ALE_X0M1VfsMR7f
level 2: final ppt:https://drive.google.com/drive/folders/1ZV5hdVa9vKrF58oD9ALE_X0M1VfsMR7f
