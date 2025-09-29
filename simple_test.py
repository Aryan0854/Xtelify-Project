#!/usr/bin/env python3
"""
Simple test to verify the 5G simulation framework works correctly
"""

import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_basic_simulation():
    """Test basic simulation functionality without complex dependencies."""
    print("Testing 5G Simulation Framework...")

    try:
        # Test basic imports
        from src.user import User, TrafficType, UserMobility
        from src.cell import Cell
        print("[OK] Core imports successful")

        # Create basic components
        user = User(0, [0, 0], UserMobility.STATIONARY)
        user.set_traffic_requirements(TrafficType.VIDEO)
        print("[OK] User creation successful")

        cell = Cell(0, [0, 0], 1000.0)
        cell.add_user(user)
        print("[OK] Cell creation and user connection successful")

        # Test basic calculations
        throughput = cell.calculate_throughput(user)
        latency = cell.calculate_latency(user)
        qoe = user.calculate_qoe_score(throughput, latency, 0.01)

        print(f"[OK] Performance calculations successful:")
        print(".2f")
        print(".1f")
        print(".2f")

        # Test baseline scheduler
        from src.scheduler_baseline import BaselineScheduler
        scheduler = BaselineScheduler()
        allocations = scheduler.allocate_resources(cell, list(cell.connected_users))
        print(f"[OK] Baseline scheduler allocation: {allocations}")

        print("\n[SUCCESS] Basic simulation test completed successfully!")
        print("The framework is working correctly.")
        print("\nTo run the full simulation:")
        print("  python main.py --demo")
        print("  python main.py --full")
        print("  python main.py --interactive")

        return True

    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_basic_simulation()
    sys.exit(0 if success else 1)