"""
Simple test to demonstrate the failure classifier
"""
from src.failure_classifier import FailureClassifier, TestScorer


def test_failure_classifier():
    classifier = FailureClassifier()

    test_cases = [
        # (log_content, expected_type)
        ("connection timeout after 30s", "transient"),
        ("503 Service Unavailable", "transient"),
        ("rate limit exceeded", "transient"),

        ("port 5432 already in use", "environmental"),
        ("GOPATH not set", "environmental"),
        ("permission denied: /etc/passwd", "environmental"),

        ("Test sometimes fails randomly", "flaky"),
        ("intermittent race condition detected", "flaky"),

        ("assertion error: expected 5 got 3", "critical"),
        ("segmentation fault", "critical"),
    ]

    print("\n📋 Testing Failure Classifier\n")
    print(f"{'Log Content':<50} {'Classified As':<15} {'Confidence':<12}")
    print("-" * 77)

    for log, expected in test_cases:
        failure_type, confidence = classifier.classify_failure(log)
        status = "✓" if failure_type == expected else "✗"
        print(f"{status} {log:<48} {failure_type:<15} {confidence:.0%}")

    print("\n✓ Classification test complete\n")


def test_test_scorer():
    scorer = TestScorer()

    print("\n🧪 Testing Test Scorer\n")

    # Simulate a stable test (always passes)
    print("Adding results for 'test_user_login':")
    for _ in range(20):
        scorer.add_result("test_user_login", True)

    flakiness = scorer.get_flakiness_score("test_user_login")
    print(f"  Flakiness score: {flakiness:.2f} (stable)")
    print(f"  Is flaky: {scorer.is_flaky('test_user_login')}")

    # Simulate a flaky test (alternates pass/fail)
    print("\nAdding results for 'test_payment_checkout':")
    for _ in range(10):
        scorer.add_result("test_payment_checkout", True)
        scorer.add_result("test_payment_checkout", False)

    flakiness = scorer.get_flakiness_score("test_payment_checkout")
    print(f"  Flakiness score: {flakiness:.2f} (flaky)")
    print(f"  Is flaky: {scorer.is_flaky('test_payment_checkout')}")

    print("\n✓ Test scorer test complete\n")


if __name__ == "__main__":
    test_failure_classifier()
    test_test_scorer()
