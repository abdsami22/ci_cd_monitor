import re
from typing import Tuple

class FailureClassifier:
    """Rule-based failure classifier for CI/CD failures"""

    # Keywords for different failure types
    FLAKY_KEYWORDS = [
        "timeout", "intermittent", "race condition", "flaky",
        "random", "sometimes"
    ]

    TRANSIENT_KEYWORDS = [
        "connection timeout", "connection reset", "network",
        "503", "502", "temporarily unavailable", "try again",
        "rate limit", "throttle"
    ]

    ENV_KEYWORDS = [
        "port already in use", "missing dependency", "not found",
        "environment variable", "config", "permission denied",
        "certificate", "auth", "credential"
    ]

    def classify_failure(self, log_content: str, failure_reason: str = "") -> Tuple[str, float]:
        """
        Classify a failure as: critical, flaky, transient, or environmental
        Returns: (severity, confidence)
        """
        text = (log_content + " " + failure_reason).lower()

        # Check for transient first (highest priority - can retry)
        if self._matches_keywords(text, self.TRANSIENT_KEYWORDS):
            return "transient", 0.9

        # Check for environmental
        if self._matches_keywords(text, self.ENV_KEYWORDS):
            return "environmental", 0.85

        # Check for flaky
        if self._matches_keywords(text, self.FLAKY_KEYWORDS):
            return "flaky", 0.8

        # Default to critical
        return "critical", 0.5

    def _matches_keywords(self, text: str, keywords: list) -> bool:
        """Check if any keywords match in text"""
        return any(keyword in text for keyword in keywords)

    def get_severity_score(self, failure_type: str) -> int:
        """Score: 1=low, 2=medium, 3=high (critical)"""
        scores = {
            "flaky": 1,
            "transient": 1,
            "environmental": 2,
            "critical": 3
        }
        return scores.get(failure_type, 3)


class TestScorer:
    """Score test stability based on pass/fail history"""

    def __init__(self):
        self.test_history = {}  # {test_name: [results]}

    def add_result(self, test_name: str, passed: bool):
        """Add a test result to history"""
        if test_name not in self.test_history:
            self.test_history[test_name] = []
        self.test_history[test_name].append(passed)

    def get_flakiness_score(self, test_name: str) -> float:
        """
        Return flakiness score 0-1
        1.0 = 100% flaky (fails and passes randomly)
        0.0 = stable (always passes or always fails)
        """
        if test_name not in self.test_history or len(self.test_history[test_name]) < 2:
            return 0.0

        results = self.test_history[test_name][-100:]  # Last 100 runs
        passes = sum(results)
        total = len(results)
        pass_rate = passes / total

        # Flakiness is highest when ~50% pass rate
        # Formula: 4 * pass_rate * (1 - pass_rate)
        flakiness = 4 * pass_rate * (1 - pass_rate)
        return min(flakiness, 1.0)

    def is_flaky(self, test_name: str, threshold=0.3) -> bool:
        """Check if test is considered flaky"""
        return self.get_flakiness_score(test_name) > threshold


if __name__ == "__main__":
    classifier = FailureClassifier()

    # Test cases
    test_cases = [
        ("connection timeout error", "FAILED"),
        ("port already in use", "FAILED"),
        ("test_something failed", "FAILED"),
        ("race condition detected in test", "FAILED")
    ]

    for log, reason in test_cases:
        failure_type, confidence = classifier.classify_failure(log, reason)
        print(f"Log: {log} -> Type: {failure_type}, Confidence: {confidence}")

    # Test scorer
    scorer = TestScorer()
    for _ in range(10):
        scorer.add_result("test_user_login", True)
        scorer.add_result("test_user_login", False)

    flakiness = scorer.get_flakiness_score("test_user_login")
    print(f"\nFlakiness score: {flakiness:.2f}")
    print(f"Is flaky: {scorer.is_flaky('test_user_login')}")
