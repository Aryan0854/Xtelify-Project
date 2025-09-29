#!/usr/bin/env python3
"""
5G Simulation Framework - AI-Driven Adaptive Resource Management (AI-ARM) vs Traditional Scheduler

This framework simulates a 5G network environment and compares the performance of:
1. Traditional baseline scheduler (static/round-robin resource allocation)
2. AI-driven adaptive scheduler (reinforcement learning-based resource allocation)

Usage:
    python main.py                    # Run quick demo
    python main.py --full             # Run full comparison
    python main.py --baseline-only    # Run only baseline scheduler
    python main.py --ai-only          # Run only AI scheduler
    python main.py --config config.json  # Use custom configuration

Author: AI Assistant
"""

import argparse
import json
import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.simulation_runner import SimulationRunner, SchedulerMode, run_quick_demo
from src.user import UserMobility, TrafficType


def load_config(config_file: str) -> dict:
    """Load configuration from JSON file."""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Configuration file {config_file} not found. Using default configuration.")
        return {}
    except json.JSONDecodeError:
        print(f"Invalid JSON in {config_file}. Using default configuration.")
        return {}


def run_baseline_only(config: dict) -> None:
    """Run simulation with baseline scheduler only."""
    print("=== Running Baseline Scheduler Only ===")

    runner = SimulationRunner(config)
    runner.initialize_network()
    runner.switch_mode(SchedulerMode.BASELINE)

    results = runner.run_simulation()
    print("\nBaseline Results Summary:")
    network_summary = results.get('network_summary', {})
    if network_summary:
        print(f"Total Throughput: {network_summary.get('avg_total_throughput', 0):.2f} Mbps")
        print(f"Average QoE: {network_summary.get('avg_qoe_score', 0):.2f}")
        print(f"Fairness Index: {network_summary.get('avg_fairness_index', 0):.3f}")

    # Generate visualizations
    from src.visualization import SimulationVisualizer
    visualizer = SimulationVisualizer()
    visualizer.create_time_series_plots(runner.metrics_collector, "Baseline Only")
    visualizer.create_user_experience_analysis(runner.metrics_collector, "Baseline Only")


def run_ai_only(config: dict) -> None:
    """Run simulation with AI scheduler only."""
    print("=== Running AI-Driven Scheduler Only ===")

    runner = SimulationRunner(config)
    runner.initialize_network()
    runner.switch_mode(SchedulerMode.AI_DRIVEN)

    results = runner.run_simulation()
    print("\nAI Results Summary:")
    network_summary = results.get('network_summary', {})
    if network_summary:
        print(f"Total Throughput: {network_summary.get('avg_total_throughput', 0):.2f} Mbps")
        print(f"Average QoE: {network_summary.get('avg_qoe_score', 0):.2f}")
        print(f"Fairness Index: {network_summary.get('avg_fairness_index', 0):.3f}")

    # Generate visualizations
    from src.visualization import SimulationVisualizer
    visualizer = SimulationVisualizer()
    visualizer.create_time_series_plots(runner.metrics_collector, "AI Only")
    visualizer.create_user_experience_analysis(runner.metrics_collector, "AI Only")


def run_full_comparison(config: dict) -> None:
    """Run full comparison between baseline and AI schedulers."""
    print("=== Running Full Scheduler Comparison ===")

    runner = SimulationRunner(config)
    runner.initialize_network()

    results = runner.compare_schedulers()

    print("\nDetailed results saved to 'results' directory")
    print("Generated visualization files:")
    for file in os.listdir('results'):
        if file.endswith('.png'):
            print(f"  - {file}")


def interactive_mode() -> None:
    """Run in interactive mode for manual control."""
    print("=== Interactive 5G Simulation Mode ===")

    # Load default config
    config = {
        'num_cells': 3,
        'num_users': 30,
        'simulation_duration': 60.0,
        'time_step': 1.0,
        'cell_coverage_radius': 1000.0,
        'user_mobility_patterns': {
            UserMobility.STATIONARY: 0.4,
            UserMobility.WALKING: 0.4,
            UserMobility.DRIVING: 0.2
        },
        'traffic_distribution': {
            TrafficType.VIDEO: 0.3,
            TrafficType.GAMING: 0.2,
            TrafficType.VOICE: 0.2,
            TrafficType.BROWSING: 0.3
        },
        'ai_training_episodes': 30,
        'output_directory': 'results'
    }

    runner = SimulationRunner(config)
    runner.initialize_network()

    while True:
        print("\nCurrent Mode:", runner.current_mode.value.upper())
        # Show data status
        data_points = len(runner.metrics_collector.metrics_history['network'])
        if data_points > 0:
            print(f"[DATA] Available: {data_points} measurement points")
        else:
            print("[DATA] No simulation data available")

        print("\nAvailable commands:")
        print("  1. Switch to Baseline mode")
        print("  2. Switch to AI mode")
        print("  3. Run simulation (30 seconds)")
        print("  4. Show network status")
        print("  5. Generate report")
        print("  6. Clear data and reset")
        print("  7. Exit")

        try:
            choice = input("\nEnter command (1-7): ").strip()

            if choice == '1':
                runner.switch_mode(SchedulerMode.BASELINE)
            elif choice == '2':
                runner.switch_mode(SchedulerMode.AI_DRIVEN)
            elif choice == '3':
                results = runner.run_simulation(30.0)
                print("Simulation completed!")
            elif choice == '4':
                status = runner.get_network_status()
                print(f"Connected users: {status['connected_users']}/{status['num_users']}")
                print(f"Current mode: {status['current_mode']}")
                print(f"Cells: {status['num_cells']}")

                # Show latest metrics if available
                latest_metrics = status.get('latest_metrics', {})
                if latest_metrics and 'network' in latest_metrics:
                    network = latest_metrics['network']
                    print("Latest network metrics:")
                    print(f"  Throughput: {network.get('total_throughput', 0):.2f} Mbps")
                    print(f"  QoE Score: {network.get('average_qoe', 0):.2f}")
                    print(f"  Fairness: {network.get('fairness_index', 0):.3f}")
                else:
                    print("No metrics available (run simulation first)")
            elif choice == '5':
                # Check if we have simulation data
                if not runner.metrics_collector.metrics_history['network']:
                    print("No simulation data available. Please run a simulation first (option 3).")
                    print("Would you like to run a quick 10-second simulation? (y/n)")
                    response = input().strip().lower()
                    if response == 'y':
                        print("Running quick simulation...")
                        results = runner.run_simulation(10.0)
                        print("Quick simulation completed!")
                    else:
                        continue

                # Generate report if we have data
                if runner.metrics_collector.metrics_history['network']:
                    from src.visualization import SimulationVisualizer
                    visualizer = SimulationVisualizer()
                    visualizer.create_time_series_plots(runner.metrics_collector, f"Interactive_{runner.current_mode.value}")
                    visualizer.create_user_experience_analysis(runner.metrics_collector, f"Interactive_{runner.current_mode.value}")
                    print("Report generated in 'results' directory")
                    print("Generated files:")
                    for file in os.listdir('results'):
                        if file.endswith('.png') and f"Interactive_{runner.current_mode.value}" in file:
                            print(f"  - {file}")
                else:
                    print("Still no data available. Please run a simulation first.")
            elif choice == '6':
                # Clear data and reset
                runner.metrics_collector = type(runner.metrics_collector)()  # Reset metrics
                print("Data cleared and metrics reset.")
            elif choice == '7':
                print("Exiting interactive mode...")
                break
            else:
                print("Invalid command. Please try again.")

        except KeyboardInterrupt:
            print("\nExiting interactive mode...")
            break
        except Exception as e:
            print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description='5G Simulation Framework')
    parser.add_argument('--config', type=str, help='Path to configuration JSON file')
    parser.add_argument('--baseline-only', action='store_true', help='Run baseline scheduler only')
    parser.add_argument('--ai-only', action='store_true', help='Run AI scheduler only')
    parser.add_argument('--full', action='store_true', help='Run full comparison (default)')
    parser.add_argument('--interactive', action='store_true', help='Run in interactive mode')
    parser.add_argument('--demo', action='store_true', help='Run quick demo')

    args = parser.parse_args()

    # Load configuration
    config = {}
    if args.config:
        config = load_config(args.config)

    # Ensure results directory exists
    os.makedirs('results', exist_ok=True)

    try:
        if args.demo:
            run_quick_demo()
        elif args.interactive:
            interactive_mode()
        elif args.baseline_only:
            run_baseline_only(config)
        elif args.ai_only:
            run_ai_only(config)
        else:  # Default: full comparison
            run_full_comparison(config)

    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    except Exception as e:
        print(f"Error running simulation: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())