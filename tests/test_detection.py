
import unittest

from agents.anomaly_detector import detect_anomalies


class TestAnomalyDetection(unittest.TestCase):

    def setUp(self):
        self.normal = {
            "timestamp": "10:00",
            "pipeline": "Pipeline_A",
            "records_processed": "10000",
            "expected_records": "10000",
            "execution_time_seconds": "12",
            "expected_execution_time_seconds": "15",
            "status": "success"
        }

    def test_normal_pipeline(self):
        result = detect_anomalies([self.normal])
        self.assertEqual(len(result), 0)

    def test_volume_drop(self):
        row = self.normal.copy()
        row["records_processed"] = "2000"

        result = detect_anomalies([row])

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["severity"], "HIGH")

    def test_failed_pipeline(self):
        row = self.normal.copy()
        row["status"] = "failed"

        result = detect_anomalies([row])

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["severity"], "CRITICAL")

    def test_execution_delay(self):
        row = self.normal.copy()
        row["execution_time_seconds"] = "65"

        result = detect_anomalies([row])

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["severity"], "HIGH")


if __name__ == "__main__":
    unittest.main()
