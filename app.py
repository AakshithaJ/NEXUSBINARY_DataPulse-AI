
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
REPORT_FILE = BASE_DIR / "reports" / "incident_report.json"
METRICS_FILE = BASE_DIR / "data" / "metrics.csv"

st.set_page_config(
    page_title="DataPulse AI | Incident Intelligence",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# PURPLE AND WHITE THEME
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #FAF9FF;
        color: #24143D;
    }

    [data-testid="stHeader"] {
        background-color: #FAF9FF;
    }

    [data-testid="stSidebar"] {
        background-color: #4C1D95;
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    [data-testid="stSidebar"] .stRadio label {
        color: white !important;
    }

    h1, h2, h3 {
        color: #4C1D95 !important;
    }

    p, label, .stMarkdown {
        color: #35234D;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E9D5FF;
        box-shadow: 0 3px 12px rgba(76, 29, 149, 0.07);
    }

    [data-testid="stMetricLabel"] {
        color: #6B4A91 !important;
    }

    [data-testid="stMetricValue"] {
        color: #4C1D95 !important;
    }

    .stButton > button {
        background-color: #7C3AED;
        color: white;
        border: none;
        border-radius: 9px;
        padding: 9px 18px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background-color: #4C1D95;
        color: white;
        border: none;
    }

    div[data-testid="stSelectbox"] > div > div {
        background-color: white;
        border-radius: 8px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #E9D5FF;
        border-radius: 10px;
    }

    .main-title {
        color: #4C1D95;
        font-size: 34px;
        font-weight: 800;
        margin-bottom: 0;
    }

    .subtitle {
        color: #8065A5;
        font-size: 15px;
        margin-top: 5px;
    }

    .section-card {
        background-color: white;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E9D5FF;
        margin-bottom: 15px;
    }

    .incident-card {
        background-color: white;
        padding: 17px;
        border-radius: 12px;
        border-left: 5px solid #7C3AED;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(76, 29, 149, 0.06);
    }

    .footer {
        text-align: center;
        color: #8065A5;
        padding: 20px;
        font-size: 13px;
    }

    hr {
        border-color: #E9D5FF;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

def load_report():
    if not REPORT_FILE.exists():
        return {}

    try:
        with open(REPORT_FILE, "r", encoding="utf-8-sig") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}


def load_metrics():
    if not METRICS_FILE.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(METRICS_FILE, encoding="utf-8-sig")
    except Exception:
        return pd.DataFrame()


report = load_report()
metrics_df = load_metrics()


# --------------------------------------------------
# NORMALIZE REPORT DATA
# --------------------------------------------------

def get_list(data, *keys):
    """Return the first list found under the given keys."""
    for key in keys:
        value = data.get(key) if isinstance(data, dict) else None
        if isinstance(value, list):
            return value
    return []


incidents = get_list(report, "incidents", "findings", "detected_incidents")
timeline = get_list(report, "timeline", "events")
dependencies = get_list(
    report,
    "dependencies",
    "dependency_analysis",
    "dependency_results"
)


def get_value(data, *keys, default="Not available"):
    if not isinstance(data, dict):
        return default

    for key in keys:
        if key in data and data[key] is not None:
            return data[key]

    return default


def get_incident(item):
    if not isinstance(item, dict):
        return {}

    value = item.get("incident", item)
    return value if isinstance(value, dict) else {}


def get_diagnosis(item):
    if not isinstance(item, dict):
        return {}

    value = item.get("diagnosis", item.get("root_cause", {}))

    if isinstance(value, dict):
        return value

    return {"root_cause": value}


def get_evidence(item):
    if not isinstance(item, dict):
        return []

    evidence = item.get("evidence", [])

    if isinstance(evidence, list):
        return evidence

    if isinstance(evidence, dict):
        return [evidence]

    return []


def severity_of(item):
    incident = get_incident(item)

    return str(
        get_value(item, "severity", default=None)
        if item.get("severity")
        else get_value(incident, "severity", default="UNKNOWN")
    ).upper()


def pipeline_of(item):
    incident = get_incident(item)

    return str(
        get_value(
            item,
            "pipeline",
            default=get_value(
                incident,
                "pipeline",
                "pipeline_name",
                default="Unknown pipeline"
            )
        )
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown("# 📡 DataPulse AI")
    st.markdown("### INCIDENT INTELLIGENCE")
    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Incident Details",
            "Pipeline Monitoring",
            "Incident Timeline",
            "Dependency Analysis"
        ]
    )

    st.markdown("---")
    st.markdown("### CONTROL CENTER")

    if st.button("🔄 Refresh Dashboard", use_container_width=True):
        st.rerun()

    if st.button("▶ Run Incident Detection", use_container_width=True):
        with st.spinner("Running incident detection..."):
            try:
                result = subprocess.run(
                    [sys.executable, str(BASE_DIR / "main.py")],
                    cwd=str(BASE_DIR),
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                if result.returncode == 0:
                    st.success("Detection completed successfully!")
                    st.rerun()
                else:
                    st.error("Detection failed.")
                    st.code(result.stderr or result.stdout)

            except subprocess.TimeoutExpired:
                st.error("Detection took too long and was stopped.")
            except Exception as error:
                st.error(f"Error: {error}")

    st.markdown("---")
    st.caption("DataPulse AI | NEXUSBINARY")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">📡 DataPulse AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Intelligent Data Pipeline Monitoring, '
    'Incident Detection & Root Cause Diagnosis</div>',
    unsafe_allow_html=True
)

st.markdown("---")


# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    st.subheader("System Overview")
    st.write("Monitor pipeline health and investigate detected incidents.")

    total_incidents = len(incidents)

    critical_count = sum(
        severity_of(item) == "CRITICAL" for item in incidents
    )

    high_count = sum(
        severity_of(item) == "HIGH" for item in incidents
    )

    medium_count = sum(
        severity_of(item) == "MEDIUM" for item in incidents
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Incidents", total_incidents)
    col2.metric("Critical", critical_count)
    col3.metric("High", high_count)
    col4.metric("Medium", medium_count)

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.markdown("### Incident Severity")

        severity_data = pd.DataFrame({
            "Severity": ["Critical", "High", "Medium"],
            "Count": [
                critical_count,
                high_count,
                medium_count
            ]
        })

        if severity_data["Count"].sum() > 0:
            st.bar_chart(
                severity_data.set_index("Severity"),
                color="#7C3AED"
            )
        else:
            st.info("No incidents available.")

    with right:
        st.markdown("### Pipeline Status")

        if not metrics_df.empty and "status" in metrics_df.columns:
            status_data = (
                metrics_df["status"]
                .astype(str)
                .str.lower()
                .value_counts()
            )

            st.bar_chart(status_data, color="#A78BFA")
        else:
            st.info("Pipeline status data unavailable.")

    st.markdown("---")
    st.markdown("### Recent Incidents")

    if incidents:
        for item in incidents:
            pipeline = pipeline_of(item)
            severity = severity_of(item)
            diagnosis = get_diagnosis(item)

            root_cause = get_value(
                diagnosis,
                "root_cause",
                "cause",
                "description",
                default="Diagnosis pending"
            )

            st.markdown(
                f"""
                <div class="incident-card">
                    <b>{pipeline}</b><br>
                    Severity: <b>{severity}</b><br>
                    Root Cause: {root_cause}
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        st.success("No incidents found in the current report.")

    if not report:
        st.warning(
            "No incident report found. Run incident detection to generate one."
        )


# --------------------------------------------------
# INCIDENT DETAILS PAGE
# --------------------------------------------------

elif page == "Incident Details":

    st.subheader("🔍 Incident Investigation")
    st.write("Inspect incident signals, evidence and root cause diagnosis.")

    if incidents:

        pipeline_names = list(dict.fromkeys(
            pipeline_of(item) for item in incidents
        ))

        selected_pipeline = st.selectbox(
            "Select Pipeline",
            pipeline_names
        )

        selected_item = next(
            item for item in incidents
            if pipeline_of(item) == selected_pipeline
        )

        incident = get_incident(selected_item)
        diagnosis = get_diagnosis(selected_item)

        severity = severity_of(selected_item)

        root_cause = get_value(
            diagnosis,
            "root_cause",
            "cause",
            "description",
            default="Root cause not identified"
        )

        domain = get_value(
            diagnosis,
            "failure_domain",
            "domain",
            default="Unknown"
        )

        confidence = get_value(
            diagnosis,
            "confidence",
            default=0
        )

        try:
            confidence = float(confidence)
            if confidence > 1:
                confidence = confidence / 100
            confidence = max(0, min(1, confidence))
        except (TypeError, ValueError):
            confidence = 0

        st.markdown("### Incident Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric("Pipeline", selected_pipeline)
        c2.metric("Severity", severity)
        c3.metric("Failure Domain", str(domain))

        st.markdown("---")

        st.markdown("### Root Cause Diagnosis")

        st.markdown(
            f"""
            <div class="section-card">
                <h3>🧠 Identified Root Cause</h3>
                <p>{root_cause}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.write("Diagnosis Confidence")
        st.progress(confidence)
        st.caption(f"{confidence * 100:.0f}% rule-based confidence estimate")

        st.markdown("---")

        st.markdown("### Detection Signals")

        signals = get_value(
            incident,
            "signals",
            "anomalies",
            default=[]
        )

        if isinstance(signals, list) and signals:
            for signal in signals:
                if isinstance(signal, dict):
                    description = get_value(
                        signal,
                        "description",
                        "message",
                        "reason",
                        "type"
                    )
                    st.warning(str(description))
                else:
                    st.warning(str(signal))
        else:
            st.info("No individual detection signals were recorded.")

        st.markdown("---")

        st.markdown("### Supporting Evidence")

        evidence = get_evidence(selected_item)

        if evidence:
            for entry in evidence:
                if isinstance(entry, dict):
                    timestamp = get_value(entry, "timestamp")
                    level = get_value(entry, "level")
                    message = get_value(entry, "message", "description")

                    st.markdown(
                        f"""
                        <div class="section-card">
                            <b>Timestamp:</b> {timestamp}<br>
                            <b>Level:</b> {level}<br>
                            <b>Evidence:</b> {message}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                else:
                    st.write(entry)
        else:
            st.info("No supporting log evidence found.")

    else:
        st.info("No incidents available. Run detection first.")


# --------------------------------------------------
# PIPELINE MONITORING PAGE
# --------------------------------------------------

elif page == "Pipeline Monitoring":

    st.subheader("📊 Pipeline Monitoring")
    st.write("Monitor execution metrics and pipeline performance.")

    if not metrics_df.empty:

        col1, col2 = st.columns(2)

        col1.metric("Metric Records", len(metrics_df))

        pipeline_count = (
            metrics_df["pipeline"].nunique()
            if "pipeline" in metrics_df.columns
            else 0
        )

        col2.metric("Pipelines Monitored", pipeline_count)

        st.markdown("---")

        st.markdown("### Pipeline Metrics")

        st.dataframe(
            metrics_df,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")

        if (
            "pipeline" in metrics_df.columns
            and "records_processed" in metrics_df.columns
        ):
            st.markdown("### Records Processed")

            records_chart = metrics_df[
                ["pipeline", "records_processed"]
            ].copy()

            records_chart["records_processed"] = pd.to_numeric(
                records_chart["records_processed"],
                errors="coerce"
            )

            records_chart = records_chart.dropna()

            st.bar_chart(
                records_chart.set_index("pipeline"),
                color="#7C3AED"
            )

        if (
            "pipeline" in metrics_df.columns
            and "execution_time_seconds" in metrics_df.columns
        ):
            st.markdown("### Execution Time")

            execution_chart = metrics_df[
                ["pipeline", "execution_time_seconds"]
            ].copy()

            execution_chart["execution_time_seconds"] = pd.to_numeric(
                execution_chart["execution_time_seconds"],
                errors="coerce"
            )

            execution_chart = execution_chart.dropna()

            st.bar_chart(
                execution_chart.set_index("pipeline"),
                color="#A78BFA"
            )

    else:
        st.warning("Metrics data not found. Check data/metrics.csv.")


# --------------------------------------------------
# INCIDENT TIMELINE PAGE
# --------------------------------------------------

elif page == "Incident Timeline":

    st.subheader("🕒 Incident Timeline")
    st.write("Understand the sequence of pipeline events.")

    if timeline:

        timeline_df = pd.DataFrame(timeline)

        st.markdown("### Event History")

        st.dataframe(
            timeline_df,
            use_container_width=True,
            hide_index=True
        )

        timestamp_column = next(
            (
                column for column in ["timestamp", "time", "datetime"]
                if column in timeline_df.columns
            ),
            None
        )

        if timestamp_column:
            st.markdown("### Event Sequence")

            for _, event in timeline_df.iterrows():
                st.markdown(
                    f"""
                    <div class="incident-card">
                        <b>{event.get(timestamp_column, 'Unknown time')}</b><br>
                        {event.to_dict()}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    else:
        st.info(
            "No timeline data found in the report. "
            "Check the timeline section of incident_report.json."
        )


# --------------------------------------------------
# DEPENDENCY ANALYSIS PAGE
# --------------------------------------------------

elif page == "Dependency Analysis":

    st.subheader("🔗 Pipeline Dependency Analysis")
    st.write(
        "Explore downstream pipelines that may be affected by an incident."
    )

    if dependencies:

        st.markdown("### Dependency Results")

        for item in dependencies:

            if isinstance(item, dict):

                pipeline = get_value(
                    item,
                    "pipeline",
                    "source",
                    "incident_pipeline",
                    default="Unknown pipeline"
                )

                affected = get_value(
                    item,
                    "affected_pipelines",
                    "downstream",
                    "dependencies",
                    "impacted_pipelines",
                    default=[]
                )

                st.markdown(
                    f"""
                    <div class="section-card">
                        <h3>📌 {pipeline}</h3>
                        <b>Potential downstream impact</b>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if isinstance(affected, list) and affected:
                    for name in affected:
                        if isinstance(name, dict):
                            name = get_value(
                                name,
                                "pipeline",
                                "name",
                                default=str(name)
                            )
                        st.write(f"➡️ {name}")
                elif isinstance(affected, str):
                    st.write(affected)
                else:
                    st.info("No downstream pipelines listed.")

            else:
                st.write(item)

    else:
        dependency_file = BASE_DIR / "data" / "dependencies.json"

        if dependency_file.exists():
            try:
                with open(
                    dependency_file,
                    "r",
                    encoding="utf-8-sig"
                ) as file:
                    dependency_data = json.load(file)

                dependency_map = dependency_data.get("dependencies", {})

                if dependency_map:
                    for pipeline, downstream in dependency_map.items():
                        st.markdown(
                            f"""
                            <div class="section-card">
                                <h3>📌 {pipeline}</h3>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                        if downstream:
                            for name in downstream:
                                st.write(f"➡️ {name}")
                        else:
                            st.caption("No downstream dependencies.")

                else:
                    st.info("No dependency information available.")

            except Exception as error:
                st.error(f"Could not read dependency file: {error}")

        else:
            st.info("Dependency information not found.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown(
    """
    <div class="footer">
        <b>DataPulse AI</b> | Incident Intelligence System<br>
        Developed by NEXUSBINARY<br>
        Read-only incident analysis • Evidence-based diagnosis
    </div>
    """,
    unsafe_allow_html=True
)
