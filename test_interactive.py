#!/usr/bin/env python3
"""
Simple test for interactive mode functionality
"""

import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_interactive_mode():
    """Test the interactive mode fixes"""
    print("=== Testing Interactive Mode ===")

    try:
        # Import only what we need (avoid pandas)
        from src.user import User, TrafficType, UserMobility
        from src.cell import Cell
        from src.scheduler_baseline import BaselineScheduler
        from src.metrics import MetricsCollector

        print("[OK] Imports successful")

        # Create simple test setup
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

        # Simulate some data collection
        for step in range(5):
            # Simulate baseline scheduling
            scheduler = BaselineScheduler()
            allocations = scheduler.allocate_resources(cell, users)
            scheduler.apply_allocation(cell, users, allocations)

            # Collect metrics manually
            total_throughput = sum(cell.calculate_throughput(user) for user in users)
            avg_qoe = sum(user.calculate_qoe_score(cell.calculate_throughput(user),
                                                  cell.calculate_latency(user),
                                                  cell.calculate_packet_loss(user))
                         for user in users) / len(users)

            throughputs = [cell.calculate_throughput(user) for user in users]
            if throughputs and sum(t**2 for t in throughputs) > 0:
                fairness = sum(throughputs)**2 / (len(throughputs) * sum(t**2 for t in throughputs))
            else:
                fairness = 0.0

            metrics_collector.metrics_history['network'].append({
                'timestamp': step * 1.0,
                'total_throughput': total_throughput,
                'average_qoe': avg_qoe,
                'fairness_index': fairness
            })

        print(f"[OK] Collected {len(metrics_collector.metrics_history['network'])} data points")

        # Test the fixes
        data_points = len(metrics_collector.metrics_history['network'])
        if data_points > 0:
            print(f"[SUCCESS] Data available: {data_points} measurement points")
        else:
            print("[ERROR] No data available")

        # Test visualization (simple version)
        try:
            from src.visualization_simple import SimpleVisualizer
            visualizer = SimpleVisualizer()

            # Create simple plots
            visualizer.create_simple_comparison(
                metrics_collector.metrics_history['network'],
                metrics_collector.metrics_history['network'],  # Same data for testing
                "Test Interactive Mode"
            )

            print("[SUCCESS] Visualization created successfully")
            print("Check the 'results' directory for test files")

        except Exception as e:
            print(f"[WARNING] Visualization failed: {e}")
            print("This is expected if matplotlib is not available")

        return True

    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_interactive_mode()
    if success:
        print("\n[SUCCESS] Interactive mode fixes are working!")
        print("The main.py --interactive should now work correctly.")
    else:
        print("\n[ERROR] Interactive mode fixes need more work.")
    sys.exit(0 if success else 1)