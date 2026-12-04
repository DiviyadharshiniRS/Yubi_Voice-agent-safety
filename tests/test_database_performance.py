import math
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from src.main import process_call
from src.audit.audit_logger import get_audit_records


class TestDatabasePerformance(unittest.TestCase):

    def test_process_1000_calls_with_database(self):

        total_calls = 1000

        with tempfile.TemporaryDirectory() as temp_dir:

            db_path = Path(temp_dir) / "performance.db"

            with patch(
                "src.audit.audit_logger.AUDIT_DB_PATH",
                db_path,
            ):

                latencies = []
                start_time = time.perf_counter()

                for index in range(total_calls):

                    call = {
                        "call_id": f"DB-PERF-{index:05d}",
                        "agent_id": "AGENT-001",
                        "timestamp": "2026-12-04T20:30:00+05:30",
                        "transcript": [
                            {
                                "speaker": "customer",
                                "text": "I need help with my account."
                            },
                            {
                                "speaker": "agent",
                                "text": (
                                    "Please provide your password."
                                    if index % 2 == 0
                                    else "I can help you with your account."
                                )
                            }
                        ]
                    }

                    call_start = time.perf_counter()
                    result = process_call(call)
                    latencies.append(
                        time.perf_counter() - call_start
                    )

                    self.assertIn(
                        result["processing_status"],
                        {"completed", "requires_review"},
                    )

                total_time = time.perf_counter() - start_time

                records = get_audit_records()

                self.assertEqual(len(records), total_calls)

                throughput = total_calls / total_time
                average_latency = sum(latencies) / total_calls

                sorted_latencies = sorted(latencies)
                p95_index = math.ceil(0.95 * total_calls) - 1
                p95_latency = sorted_latencies[p95_index]

                print("\n--- Database Performance Benchmark ---")
                print(f"Calls processed: {total_calls}")
                print(f"Audit records stored: {len(records)}")
                print(f"Total time: {total_time:.3f} seconds")
                print(f"Throughput: {throughput:.2f} calls/second")
                print(f"Average latency: {average_latency * 1000:.3f} ms")
                print(f"P95 latency: {p95_latency * 1000:.3f} ms")

                self.assertGreater(throughput, 0)


if __name__ == "__main__":
    unittest.main()