#!/usr/bin/env python3
"""
Working 5G Simulation Demo - Bypasses pandas dependency issues
"""

import sys
import os
import numpy as np
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def run_working_demo():
    """Run a working demo that creates visualizations."""
    print("=== 5G Simulation Framework - Working Demo ===")

    try:
        # Import required modules (avoid pandas)
        from src.user import User, TrafficType, UserMobility
        from src.cell import Cell
        from src.scheduler_baseline import BaselineScheduler
        from src.scheduler_ai import QLearningScheduler, ResourceAllocationEnv
        from src.visualization_simple import SimpleVisualizer

        print("[OK] All imports successful")

        # Create network components
        print("\n[1/5] Creating network components...")

        # Create cell with more realistic parameters
        cell = Cell(0, np.array([0, 0]), 1000.0)

        # Create users with different traffic types and realistic positions
        users = []
        # More diverse traffic types with realistic distribution
        traffic_types = [TrafficType.VIDEO, TrafficType.VIDEO, TrafficType.GAMING,
                        TrafficType.GAMING, TrafficType.VOICE, TrafficType.VOICE,
                        TrafficType.BROWSING, TrafficType.BROWSING]

        # Add some randomness to positions and requirements
        np.random.seed()  # Use current time as seed for different results each run

        for i, traffic_type in enumerate(traffic_types):
            # Random position within cell coverage
            angle = np.random.uniform(0, 2*np.pi)
            distance = np.random.uniform(50, 900)  # Random distance from cell
            position = np.array([
                distance * np.cos(angle),
                distance * np.sin(angle)
            ])

            # Random mobility pattern
            mobility = np.random.choice([
                UserMobility.STATIONARY,
                UserMobility.WALKING,
                UserMobility.DRIVING
            ], p=[0.4, 0.4, 0.2])

            user = User(i, position, mobility)
            user.set_traffic_requirements(traffic_type)
            users.append(user)
            cell.add_user(user)

        print(f"[OK] Created cell with {len(users)} users")

        # Simulate baseline scheduling
        print("\n[2/5] Running baseline scheduler...")
        baseline_scheduler = BaselineScheduler()
        baseline_metrics = []

        for step in range(60):  # 60 time steps for more realistic simulation
            # Allocate resources
            allocations = baseline_scheduler.allocate_resources(cell, list(cell.connected_users))
            baseline_scheduler.apply_allocation(cell, list(cell.connected_users), allocations)

            # Collect metrics manually
            timestamp = step * 1.0
            total_throughput = sum(cell.calculate_throughput(user) for user in cell.connected_users)
            avg_qoe = sum(user.calculate_qoe_score(cell.calculate_throughput(user),
                                                   cell.calculate_latency(user),
                                                   cell.calculate_packet_loss(user))
                         for user in cell.connected_users) / len(cell.connected_users)

            # Simple fairness calculation
            throughputs = [cell.calculate_throughput(user) for user in cell.connected_users]
            if throughputs:
                avg_throughput = sum(throughputs) / len(throughputs)
                fairness = sum(throughputs)**2 / (len(throughputs) * sum(t**2 for t in throughputs)) if sum(t**2 for t in throughputs) > 0 else 0
            else:
                fairness = 0

            baseline_metrics.append({
                'timestamp': timestamp,
                'total_throughput': total_throughput,
                'average_qoe': avg_qoe,
                'fairness_index': fairness
            })

        print("[OK] Baseline simulation completed")

        # Simulate AI scheduling
        print("\n[3/5] Training and running AI scheduler...")

        # Create AI environment and scheduler
        ai_env = ResourceAllocationEnv(cell, list(cell.connected_users))
        ai_scheduler = QLearningScheduler(cell, list(cell.connected_users))

        # Train AI (more episodes for better learning)
        print("Training AI scheduler (20 episodes)...")
        for episode in range(20):
            reward = ai_scheduler.train_episode()
            if (episode + 1) % 5 == 0:
                print(f"Episode {episode + 1}/20, Avg Reward: {reward:.2f}")

        ai_metrics = []

        # Run AI simulation
        for step in range(60):
            # AI makes decision
            allocations = ai_scheduler.allocate_resources()
            ai_env._apply_allocations(allocations)

            # Collect metrics
            timestamp = step * 1.0
            total_throughput = sum(cell.calculate_throughput(user) for user in cell.connected_users)
            avg_qoe = sum(user.calculate_qoe_score(cell.calculate_throughput(user),
                                                   cell.calculate_latency(user),
                                                   cell.calculate_packet_loss(user))
                         for user in cell.connected_users) / len(cell.connected_users)

            throughputs = [cell.calculate_throughput(user) for user in cell.connected_users]
            if throughputs:
                fairness = sum(throughputs)**2 / (len(throughputs) * sum(t**2 for t in throughputs)) if sum(t**2 for t in throughputs) > 0 else 0
            else:
                fairness = 0

            ai_metrics.append({
                'timestamp': timestamp,
                'total_throughput': total_throughput,
                'average_qoe': avg_qoe,
                'fairness_index': fairness
            })

        print("[OK] AI simulation completed")

        # Create visualizations
        print("\n[4/5] Generating visualizations...")
        visualizer = SimpleVisualizer()

        # Create comparison plots
        visualizer.create_simple_comparison(baseline_metrics, ai_metrics,
                                          "5G Scheduler Comparison - Working Demo")
        visualizer.create_performance_summary(baseline_metrics, ai_metrics)

        print("[OK] Visualizations created")

        # Print results
        print("\n[5/5] Results Summary:")
        print("=" * 50)

        # Calculate final averages
        final_baseline = baseline_metrics[-1] if baseline_metrics else {}
        final_ai = ai_metrics[-1] if ai_metrics else {}

        print("BASELINE SCHEDULER:")
        print(f"  Throughput: {final_baseline.get('total_throughput', 0):.2f} Mbps")
        print(f"  QoE Score: {final_baseline.get('average_qoe', 0):.2f}")
        print(f"  Fairness: {final_baseline.get('fairness_index', 0):.3f}")

        print("\nAI-DRIVEN SCHEDULER:")
        print(f"  Throughput: {final_ai.get('total_throughput', 0):.2f} Mbps")
        print(f"  QoE Score: {final_ai.get('average_qoe', 0):.2f}")
        print(f"  Fairness: {final_ai.get('fairness_index', 0):.3f}")

        # Calculate improvements
        if baseline_metrics and ai_metrics:
            throughput_improvement = ((final_ai.get('total_throughput', 0) - final_baseline.get('total_throughput', 0)) /
                                    final_baseline.get('total_throughput', 1) * 100)
            qoe_improvement = ((final_ai.get('average_qoe', 0) - final_baseline.get('average_qoe', 0)) /
                             final_baseline.get('average_qoe', 1) * 100)
            fairness_improvement = ((final_ai.get('fairness_index', 0) - final_baseline.get('fairness_index', 0)) /
                                  final_baseline.get('fairness_index', 1) * 100)

            print("\nIMPROVEMENTS (AI vs Baseline):")
            print(f"  Throughput: {throughput_improvement:+.1f}%")
            print(f"  QoE Score: {qoe_improvement:+.1f}%")
            print(f"  Fairness: {fairness_improvement:+.1f}%")

        print("\n[SUCCESS] Demo completed successfully!")
        print("Check the 'results' directory for visualization files:")
        for file in os.listdir('results'):
            if file.endswith('.png'):
                print(f"  - {file}")

        return True

    except Exception as e:
        print(f"[ERROR] Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_working_demo()
    if success:
        print("\n[SUCCESS] The 5G Simulation Framework is working correctly!")
        print("You can now run:")
        print("  python working_demo.py     # This working demo")
        print("  python main.py --demo      # Full framework demo")
        print("  python main.py --full      # Complete comparison")
        print("  python main.py --interactive # Interactive mode")
    else:
        print("\n[ERROR] Demo failed. Please check the error messages above.")
    sys.exit(0 if success else 1)