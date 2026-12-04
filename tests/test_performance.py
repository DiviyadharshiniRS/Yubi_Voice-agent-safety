import time
import unittest
from unittest.mock import patch

from src.main import process_call


class TestPerformance(unittest.TestCase):

    def test_process_1000_calls(self):

        total_calls = 1000
        latencies = []

        start_time = time.perf_counter()

        # Avoid database writes during this isolated benchmark.
        with patch("src.main.log_audit_record"):

            for index in range(total_calls):

                call = {
                    "call_id": f"PERF-{index:05d}",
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
                call_end = time.perf_counter()

                latencies.append(call_end - call_start)

                self.assertIn(
                    result["processing_status"],
                    {"completed", "requires_review"}
                )

        total_time = time.perf_counter() - start_time

        throughput = total_calls / total_time
        average_latency = sum(latencies) / total_calls
        maximum_latency = max(latencies)

        print("\n--- Performance Benchmark ---")
        print(f"Total calls: {total_calls}")
        print(f"Total execution time: {total_time:.3f} seconds")
        print(f"Throughput: {throughput:.2f} calls/second")
        print(f"Average latency: {average_latency * 1000:.3f} ms")
        print(f"Maximum latency: {maximum_latency * 1000:.3f} ms")

        self.assertEqual(len(latencies), total_calls)
        self.assertGreater(throughput, 0)


if __name__ == "__main__":
    unittest.main()