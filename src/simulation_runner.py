import numpy as np
import time
from typing import List, Dict, Any, Optional, Union
from enum import Enum
from .cell import Cell
from .user import User, TrafficType, UserMobility
from .traffic import TrafficGenerator, NetworkLoadGenerator
from .scheduler_baseline import BaselineScheduler, StaticQoSManager
from .scheduler_ai import QLearningScheduler, AdaptiveQoSManager
from .metrics import MetricsCollector, PerformanceAnalyzer
from .visualization import SimulationVisualizer


class SchedulerMode(Enum):
    BASELINE = "baseline"
    AI_DRIVEN = "ai_driven"


class SimulationRunner:
    """Main simulation runner for 5G network scheduling comparison."""

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        self.config = config or self._get_default_config()
        self.cells: List[Cell] = []
        self.users: List[User] = []
        self.current_mode: SchedulerMode = SchedulerMode.BASELINE

        # Initialize components
        self.traffic_generator: TrafficGenerator = TrafficGenerator()
        self.load_generator: NetworkLoadGenerator = NetworkLoadGenerator()
        self.metrics_collector: MetricsCollector = MetricsCollector()
        self.visualizer: SimulationVisualizer = SimulationVisualizer()

        # Schedulers
        self.baseline_scheduler: Optional[BaselineScheduler] = None
        self.ai_schedulers: Dict[int, QLearningScheduler] = {}  # Dictionary of AI schedulers per cell
        self.baseline_qos_manager: StaticQoSManager = StaticQoSManager()
        self.ai_qos_manager: AdaptiveQoSManager = AdaptiveQoSManager()

        # Simulation state
        self.simulation_time: float = 0.0
        self.is_running: bool = False

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default simulation configuration."""
        return {
            'num_cells': 2,
            'num_users': 20,
            'simulation_duration': 30.0,  # seconds
            'time_step': 1.0,  # seconds
            'cell_coverage_radius': 1000.0,  # meters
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
            'ai_training_episodes': 20,
            'output_directory': 'results'
        }

    def initialize_network(self) -> None:
        """Initialize the 5G network with cells and users."""
        print("Initializing 5G network...")

        # Create cells
        for i in range(self.config['num_cells']):
            # Position cells in a triangular pattern
            angle = 2 * np.pi * i / self.config['num_cells']
            radius = 2000.0  # Distance between cells
            position = np.array([
                radius * np.cos(angle),
                radius * np.sin(angle)
            ])
            cell = Cell(i, position, self.config['cell_coverage_radius'])
            self.cells.append(cell)

        # Create users
        for i in range(self.config['num_users']):
            # Random position within the network area
            position = np.random.uniform(-3000, 3000, 2)

            # Assign mobility pattern
            mobility = np.random.choice(
                list(self.config['user_mobility_patterns'].keys()),
                p=list(self.config['user_mobility_patterns'].values())
            )

            user = User(i, position, mobility)
            self.users.append(user)

        # Assign traffic types to users
        self.traffic_generator.generate_user_traffic_mix(
            self.users,
            self.config['simulation_duration'],
            self.config['traffic_distribution']
        )

        # Connect users to best cells
        self._connect_users_to_cells()

        print(f"Network initialized: {len(self.cells)} cells, {len(self.users)} users")

    def _connect_users_to_cells(self) -> None:
        """Connect users to the best available cells."""
        for user in self.users:
            best_cell = None
            best_signal = -float('inf')

            for cell in self.cells:
                if cell.is_user_in_coverage(user):
                    signal_strength = user.calculate_signal_strength(cell.position)
                    if signal_strength > best_signal:
                        best_signal = signal_strength
                        best_cell = cell

            if best_cell:
                best_cell.add_user(user)

    def switch_mode(self, mode: SchedulerMode) -> None:
        """Switch between baseline and AI-driven scheduling modes."""
        if mode == self.current_mode:
            return

        print(f"Switching from {self.current_mode.value} to {mode.value} mode...")

        if mode == SchedulerMode.AI_DRIVEN:
            # Initialize AI scheduler if not already done
            if not self.ai_schedulers:
                print("Training AI scheduler...")
                self._initialize_ai_scheduler()

        self.current_mode = mode
        print(f"Successfully switched to {mode.value} mode")

    def _initialize_ai_scheduler(self) -> None:
        """Initialize and train the AI scheduler."""
        # Create AI schedulers for each cell
        self.ai_schedulers = {}

        print(f"Training AI schedulers for {len(self.cells)} cells, {self.config['ai_training_episodes']} episodes each...")

        for cell_idx, cell in enumerate(self.cells):
            print(f"Training AI scheduler for cell {cell_idx}...")

            # Create scheduler for this cell
            scheduler = QLearningScheduler(cell, cell.connected_users)

            # Train the AI scheduler
            for episode in range(self.config['ai_training_episodes']):
                reward = scheduler.train_episode()
                if (episode + 1) % 10 == 0:
                    print(f"  Cell {cell_idx}, Episode {episode + 1}/{self.config['ai_training_episodes']}, "
                          f"Average Reward: {np.mean(scheduler.episode_rewards[-10:]):.2f}")

            self.ai_schedulers[cell.cell_id] = scheduler

        print("AI scheduler training completed!")

    def run_simulation(self, duration: Optional[float] = None) -> Dict[str, Any]:
        """Run the simulation for the specified duration."""
        if duration is None:
            duration = self.config['simulation_duration']

        print(f"Starting simulation for {duration} seconds in {self.current_mode.value} mode...")
        self.is_running = True
        start_time = time.time()

        time_step = self.config['time_step']
        steps = int(duration / time_step)

        for step in range(steps):
            if not self.is_running:
                break

            current_time = step * time_step

            # Update user positions
            self._update_user_positions(time_step)

            # Perform scheduling based on current mode
            if self.current_mode == SchedulerMode.BASELINE:
                self._run_baseline_scheduling()
            else:
                self._run_ai_scheduling()

            # Collect metrics
            self.metrics_collector.collect_metrics(self.cells, self.users, time_step)

            # Update QoS managers
            self._update_qos_managers()

            # Progress reporting
            if (step + 1) % 10 == 0:
                elapsed = time.time() - start_time
                progress = (step + 1) / steps * 100
                eta = elapsed / (step + 1) * (steps - step - 1)
                print(".1f")

        self.is_running = False
        simulation_time = time.time() - start_time
        print(".2f")

        return self.metrics_collector.get_metrics_summary()

    def _update_user_positions(self, time_step: float) -> None:
        """Update positions of mobile users."""
        for user in self.users:
            user.update_position(time_step)

            # Check if user moved out of coverage and reconnect if needed
            if user.current_cell and not user.current_cell.is_user_in_coverage(user):
                user.current_cell.remove_user(user)
                self._connect_users_to_cells()

    def _run_baseline_scheduling(self) -> None:
        """Run baseline scheduling for all cells."""
        for cell in self.cells:
            if not cell.connected_users:
                continue

            # Initialize baseline scheduler for this cell if needed
            if self.baseline_scheduler is None:
                self.baseline_scheduler = BaselineScheduler()

            # Allocate resources
            allocations = self.baseline_scheduler.allocate_resources(cell, list(cell.connected_users))
            self.baseline_scheduler.apply_allocation(cell, list(cell.connected_users), allocations)

    def _run_ai_scheduling(self) -> None:
        """Run AI-driven scheduling for all cells."""
        for cell in self.cells:
            if not cell.connected_users:
                continue

            # Use the trained AI scheduler for this cell
            if cell.cell_id in self.ai_schedulers:
                scheduler = self.ai_schedulers[cell.cell_id]
                allocations = scheduler.allocate_resources()
                scheduler.env._apply_allocations(allocations)

    def _update_qos_managers(self) -> None:
        """Update QoS managers with current performance data."""
        for user in self.users:
            if user.current_cell is None:
                continue

            throughput = user.current_cell.calculate_throughput(user)
            latency = user.current_cell.calculate_latency(user)
            packet_loss = user.current_cell.calculate_packet_loss(user)

            # Update both QoS managers
            self.baseline_qos_manager.enforce_qos(user.current_cell, [user])
            self.ai_qos_manager.update_thresholds(user, throughput, latency, packet_loss)

    def compare_schedulers(self) -> Dict[str, Any]:
        """Run comparison between baseline and AI schedulers."""
        print("Running scheduler comparison...")

        # Create metrics collectors
        baseline_metrics = MetricsCollector()
        ai_metrics = MetricsCollector()

        # Run baseline simulation
        print("\n=== Running Baseline Scheduler ===")
        self.switch_mode(SchedulerMode.BASELINE)
        self.metrics_collector = baseline_metrics
        baseline_results = self.run_simulation()

        # Run AI simulation
        print("\n=== Running AI-Driven Scheduler ===")
        self.switch_mode(SchedulerMode.AI_DRIVEN)
        self.metrics_collector = ai_metrics
        ai_results = self.run_simulation()

        # Generate comparison report
        analyzer = PerformanceAnalyzer(baseline_metrics)
        baseline_summary = baseline_results.get('network_summary', {})
        ai_summary = ai_results.get('network_summary', {})
        comparison = analyzer.analyze_performance_comparison(baseline_summary, ai_summary)

        # Print comparison results
        print("\n=== Comparison Results ===")
        for metric, data in comparison.items():
            if isinstance(data, dict) and 'improvement_percent' in data:
                improvement = data['improvement_percent']
                status = "IMPROVED" if improvement > 0 else "DEGRADED"
                print(f"{metric}: {improvement:+.1f}% ({status})")

        # Create visualizations
        try:
            self.visualizer.generate_comprehensive_report(baseline_metrics, ai_metrics)
        except Exception as e:
            print(f"Warning: Full visualization failed ({e}), using simple visualization...")
            try:
                from .visualization_simple import SimpleVisualizer
                simple_viz = SimpleVisualizer()
                baseline_data = baseline_metrics.metrics_history.get('network', [])
                ai_data = ai_metrics.metrics_history.get('network', [])
                simple_viz.create_simple_comparison(baseline_data, ai_data)
                simple_viz.create_performance_summary(baseline_data, ai_data)
            except Exception as e2:
                print(f"Warning: Simple visualization also failed ({e2})")

        return {
            'baseline_results': baseline_results,
            'ai_results': ai_results,
            'comparison': comparison,
            'baseline_metrics': baseline_metrics,
            'ai_metrics': ai_metrics
        }

    def get_network_status(self) -> Dict[str, Any]:
        """Get current network status."""
        return {
            'simulation_time': self.simulation_time,
            'current_mode': self.current_mode.value,
            'num_cells': len(self.cells),
            'num_users': len(self.users),
            'connected_users': len([u for u in self.users if u.current_cell is not None]),
            'cells': [cell.get_cell_info() for cell in self.cells],
            'latest_metrics': self.metrics_collector.get_latest_metrics()
        }

    def stop_simulation(self) -> None:
        """Stop the running simulation."""
        self.is_running = False
        print("Simulation stopped")

    def reset_simulation(self) -> None:
        """Reset the simulation to initial state."""
        self.stop_simulation()
        self.simulation_time = 0.0
        self.cells.clear()
        self.users.clear()
        self.metrics_collector = MetricsCollector()
        print("Simulation reset")


def run_quick_demo() -> None:
    """Run a quick demonstration of the 5G simulation framework."""
    print("=== 5G Simulation Framework Demo ===")

    # Create simulation with smaller scale for demo
    config = {
        'num_cells': 2,
        'num_users': 20,
        'simulation_duration': 30.0,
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
        'ai_training_episodes': 20,
        'output_directory': 'results'
    }

    runner = SimulationRunner(config)
    runner.initialize_network()

    # Run comparison
    results = runner.compare_schedulers()

    # Print summary
    print("\n=== Comparison Results ===")
    for metric, data in results['comparison'].items():
        if isinstance(data, dict) and 'improvement_percent' in data:
            print(f"{metric}: {data['improvement_percent']:+.1f}% improvement")

    print("\nDemo completed! Check the 'results' directory for visualizations.")


if __name__ == "__main__":
    run_quick_demo()