#!/usr/bin/env python3
"""
Simple test script for the 5G Simulation Framework
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_imports():
    """Test that all modules can be imported successfully."""
    try:
        from src.user import User, TrafficType, UserMobility
        from src.cell import Cell
        from src.traffic import TrafficGenerator
        from src.scheduler_baseline import BaselineScheduler
        from src.scheduler_ai import QLearningScheduler
        from src.metrics import MetricsCollector
        from src.visualization import SimulationVisualizer
        from src.simulation_runner import SimulationRunner, SchedulerMode
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality of core components."""
    try:
        from src.user import User, TrafficType, UserMobility
        from src.cell import Cell

        # Create a user
        user = User(0, [0, 0], UserMobility.STATIONARY)
        user.set_traffic_requirements(TrafficType.VIDEO)
        print(f"✅ User created: {user.get_user_info()}")

        # Create a cell
        cell = Cell(0, [0, 0], 1000.0)
        print(f"✅ Cell created: {cell.get_cell_info()}")

        # Test user-cell interaction
        cell.add_user(user)
        print(f"✅ User connected to cell: {len(cell.connected_users)} users")

        return True
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def test_scheduler():
    """Test scheduler functionality."""
    try:
        from src.user import User, TrafficType, UserMobility
        from src.cell import Cell
        from src.scheduler_baseline import BaselineScheduler

        # Create components
        cell = Cell(0, [0, 0], 1000.0)
        user = User(0, [0, 0], UserMobility.STATIONARY)
        user.set_traffic_requirements(TrafficType.VIDEO)
        cell.add_user(user)

        # Test baseline scheduler
        scheduler = BaselineScheduler()
        allocations = scheduler.allocate_resources(cell, list(cell.connected_users))
        print(f"✅ Baseline scheduler allocations: {allocations}")

        return True
    except Exception as e:
        print(f"❌ Scheduler test failed: {e}")
        return False

def main():
    print("=== 5G Simulation Framework Test ===")

    tests = [
        ("Import Test", test_imports),
        ("Basic Functionality Test", test_basic_functionality),
        ("Scheduler Test", test_scheduler)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\nRunning {test_name}...")
        if test_func():
            passed += 1

    print(f"\n=== Test Results ===")
    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("🎉 All tests passed! The framework is working correctly.")
        print("\nYou can now run:")
        print("  python main.py --demo          # Quick demo")
        print("  python main.py --full          # Full comparison")
        print("  python main.py --interactive   # Interactive mode")
    else:
        print("❌ Some tests failed. Please check the error messages above.")

    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)