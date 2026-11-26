"""
Automated Test Runner for Water Usage Calculator
Domain: Environment & Sustainability | DataSpark Challenge Project #44
"""

import unittest
import sys

def run_all_tests():
    print("=" * 70)
    print("   Water Usage Calculator — Automated Verification & Test Suite")
    print("=" * 70)
    loader = unittest.TestLoader()
    suite = loader.discover("tests", pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("=" * 70)
    if result.wasSuccessful():
        print(f"✔ ALL {result.testsRun} TESTS PASSED SUCCESSFULLY!")
        print("=" * 70)
        return 0
    else:
        print(f"✖ TEST SUITE FAILED: {len(result.failures)} failures, {len(result.errors)} errors.")
        print("=" * 70)
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
