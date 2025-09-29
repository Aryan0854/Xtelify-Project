#!/usr/bin/env python3
"""
Debug script to check metrics collection in interactive mode
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def debug_metrics_collection():
    """Debug the metrics collection issue"""
    print("=== Debugging Metrics Collection ===")

    try:
        from src.user import User, TrafficType, UserMobility
        from src.cell import Cell
        from src.metrics import MetricsCollector

        print("[OK] Imports successful")

        # Create test setup
        cell = Cell(0, [0, 0], 1000.0)
        users = []

        # Create 4 users with different traffic types
        traffic_types = [TrafficType.VIDEO, TrafficType.GAMING, TrafficType.VOICE, TrafficType.BROWSING]

        for i, traffic_type in enumerate(traffic_types):
            position = [100 + i*50, 100 + i*50]
            user = User(i, position, UserMobility.STATIONARY)
            user.set_traffic_requirements(traffic_type)
            users.append(user)
            cell.add_user(user)

        print(f"[OK] Created cell with {len(users)} users")

        # Test metrics collector
        metrics_collector = MetricsCollector()
        print(f"[DEBUG] Initial current_time: {metrics_collector.current_time}")
        print(f"[DEBUG] Collection interval: {metrics_collector.collection_interval}")

        # Simulate the exact same logic as in simulation_runner.py
        time_step = 1.0
        steps = 5  # Simulate 5 steps

        print(f"\n[DEBUG] Simulating {steps} steps with time_step={time_step}")

        for step in range(steps):
            current_time = step * time_step
            print(f"\n[DEBUG] Step {step}, current_time: {current_time}")

            # This is the exact logic from simulation_runner.py line 187
            metrics_collector.collect_metrics([cell], users, time_step)

            # Check condition from metrics.py line 23
            condition = metrics_collector.current_time % metrics_collector.collection_interval >= time_step
            print(f"[DEBUG] Collection condition: {metrics_collector.current_time} % {metrics_collector.collection_interval} >= {time_step} = {condition}")
            print(f"[DEBUG] Metrics collected so far: {len(metrics_collector.metrics_history['network'])}")

        print("\n[DEBUG] Final metrics history:")
        print(f"  Network metrics: {len(metrics_collector.metrics_history['network'])}")
        print(f"  Cell metrics: {len(metrics_collector.metrics_history.get('cell_0', []))}")
        print(f"  User metrics: {sum(len(data) for key, data in metrics_collector.metrics_history.items() if key.startswith('user_'))}")

        if metrics_collector.metrics_history['network']:
            print(f"[DEBUG] Sample network metric: {metrics_collector.metrics_history['network'][0]}")

        return True

    except Exception as e:
        print(f"[ERROR] Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = debug_metrics_collection()
    if success:
        print("\n[SUCCESS] Debug completed successfully")
    else:
        print("\n[ERROR] Debug failed")
    sys.exit(0 if success else 1)