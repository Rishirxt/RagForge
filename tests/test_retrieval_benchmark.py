import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import AsyncMock, patch

from backend.evaluation.run_retrieval_comparison import main


class FakeSession:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return False


class RetrievalBenchmarkTests(unittest.IsolatedAsyncioTestCase):
    async def test_warmups_are_excluded_from_measurements(self):
        evaluation_results = [
            {
                "precision": 1.0,
                "recall": 1.0,
                "rr": 1.0,
                "hit_rate": 1.0,
                "query": "query",
            }
        ]
        evaluator = AsyncMock(return_value=evaluation_results)
        retrievers = [object(), object(), object()]

        with (
            patch(
                "backend.evaluation.run_retrieval_comparison.AsyncSessionLocal",
                return_value=FakeSession(),
            ),
            patch(
                "backend.evaluation.run_retrieval_comparison.SemanticRetriever",
                return_value=retrievers[0],
            ),
            patch(
                "backend.evaluation.run_retrieval_comparison.BM25Retriever",
                return_value=retrievers[1],
            ),
            patch(
                "backend.evaluation.run_retrieval_comparison.HybridRetriever",
                return_value=retrievers[2],
            ),
            patch(
                "backend.evaluation.run_retrieval_comparison.evaluate_retriever_detailed",
                evaluator,
            ),
            patch(
                "backend.evaluation.run_retrieval_comparison.time.perf_counter",
                side_effect=[0.0, 1.0, 1.0, 2.0, 2.0, 3.0,
                             3.0, 4.0, 4.0, 5.0, 5.0, 6.0],
            ),
            redirect_stdout(io.StringIO()) as output,
        ):
            await main(warmups=1, repetitions=2)

        self.assertEqual(evaluator.await_count, 9)
        self.assertIn("Mean (s)", output.getvalue())
        self.assertIn("1.0000", output.getvalue())


if __name__ == "__main__":
    unittest.main()
