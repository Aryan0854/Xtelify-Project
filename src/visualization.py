import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
import os
from datetime import datetime
from .metrics import MetricsCollector
from .user import TrafficType, User


class SimulationVisualizer:
    """Creates visualizations for 5G simulation results."""

    def __init__(self, output_dir: str = "results"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # Set style
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")

    def create_comparison_dashboard(self, baseline_metrics: MetricsCollector,
                                   ai_metrics: MetricsCollector,
                                   title: str = "5G Scheduler Comparison") -> None:
        """Create a comprehensive comparison dashboard."""
        fig = plt.figure(figsize=(20, 15))
        fig.suptitle(title, fontsize=16, fontweight='bold')

        # Extract data
        baseline_network_data = baseline_metrics.metrics_history.get('network', [])
        ai_network_data = ai_metrics.metrics_history.get('network', [])

        if not baseline_network_data or not ai_network_data:
            print("Warning: No network metrics data available for plotting")
            plt.close()
            return

        baseline_network = pd.DataFrame(baseline_network_data)
        ai_network = pd.DataFrame(ai_network_data)

        # 1. Throughput comparison
        plt.subplot(3, 3, 1)
        if not baseline_network.empty and not ai_network.empty:
            plt.plot(baseline_network['timestamp'], baseline_network['total_throughput'],
                    label='Baseline', linewidth=2)
            plt.plot(ai_network['timestamp'], ai_network['total_throughput'],
                    label='AI-Driven', linewidth=2)
        plt.xlabel('Time (s)')
        plt.ylabel('Total Throughput (Mbps)')
        plt.title('Network Throughput Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # 2. Fairness index comparison
        plt.subplot(3, 3, 2)
        if not baseline_network.empty and not ai_network.empty:
            plt.plot(baseline_network['timestamp'], baseline_network['fairness_index'],
                    label='Baseline', linewidth=2)
            plt.plot(ai_network['timestamp'], ai_network['fairness_index'],
                    label='AI-Driven', linewidth=2)
        plt.xlabel('Time (s)')
        plt.ylabel('Fairness Index')
        plt.title('Fairness Index Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # 3. QoE comparison
        plt.subplot(3, 3, 3)
        if not baseline_network.empty and not ai_network.empty:
            plt.plot(baseline_network['timestamp'], baseline_network['average_qoe'],
                    label='Baseline', linewidth=2)
            plt.plot(ai_network['timestamp'], ai_network['average_qoe'],
                    label='AI-Driven', linewidth=2)
        plt.xlabel('Time (s)')
        plt.ylabel('Average QoE Score')
        plt.title('Quality of Experience Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # 4. Energy consumption comparison
        plt.subplot(3, 3, 4)
        if not baseline_network.empty and not ai_network.empty:
            plt.plot(baseline_network['timestamp'], baseline_network['total_energy_consumption'],
                    label='Baseline', linewidth=2)
            plt.plot(ai_network['timestamp'], ai_network['total_energy_consumption'],
                    label='AI-Driven', linewidth=2)
        plt.xlabel('Time (s)')
        plt.ylabel('Energy Consumption (W)')
        plt.title('Energy Consumption Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # 5. Connection ratio comparison
        plt.subplot(3, 3, 5)
        if not baseline_network.empty and not ai_network.empty:
            plt.plot(baseline_network['timestamp'], baseline_network['connection_ratio'],
                    label='Baseline', linewidth=2)
            plt.plot(ai_network['timestamp'], ai_network['connection_ratio'],
                    label='AI-Driven', linewidth=2)
        plt.xlabel('Time (s)')
        plt.ylabel('Connection Ratio')
        plt.title('User Connection Ratio')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # 6. QoE distribution comparison
        plt.subplot(3, 3, 6)
        self._plot_qoe_distribution_comparison(baseline_network, ai_network)

        # 7. Traffic type performance
        plt.subplot(3, 3, 7)
        self._plot_traffic_type_performance(baseline_metrics, ai_metrics)

        # 8. Resource utilization
        plt.subplot(3, 3, 8)
        self._plot_resource_utilization(baseline_metrics, ai_metrics)

        # 9. Performance summary
        plt.subplot(3, 3, 9)
        self._plot_performance_summary(baseline_metrics, ai_metrics)

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(os.path.join(self.output_dir, f'comparison_dashboard_{timestamp}.png'),
                   dpi=300, bbox_inches='tight')
        plt.close()

    def _plot_qoe_distribution_comparison(self, baseline_df: pd.DataFrame, ai_df: pd.DataFrame) -> None:
        """Plot QoE distribution comparison."""
        if baseline_df.empty or ai_df.empty:
            return

        # Get latest QoE distributions
        baseline_dist = baseline_df['qoe_distribution'].iloc[-1] if 'qoe_distribution' in baseline_df.columns else {}
        ai_dist = ai_df['qoe_distribution'].iloc[-1] if 'qoe_distribution' in ai_df.columns else {}

        categories = ['excellent', 'good', 'poor', 'bad']
        baseline_values = [baseline_dist.get(cat, 0) for cat in categories]
        ai_values = [ai_dist.get(cat, 0) for cat in categories]

        x = np.arange(len(categories))
        width = 0.35

        plt.bar(x - width/2, baseline_values, width, label='Baseline', alpha=0.8)
        plt.bar(x + width/2, ai_values, width, label='AI-Driven', alpha=0.8)

        plt.xlabel('QoE Category')
        plt.ylabel('Number of Users')
        plt.title('QoE Distribution')
        plt.xticks(x, [cat.capitalize() for cat in categories])
        plt.legend()

    def _plot_traffic_type_performance(self, baseline_metrics: MetricsCollector,
                                     ai_metrics: MetricsCollector) -> None:
        """Plot performance by traffic type."""
        baseline_summary = baseline_metrics.get_metrics_summary()
        ai_summary = ai_metrics.get_metrics_summary()

        traffic_types = []
        baseline_qoe = []
        ai_qoe = []

        if 'traffic_analysis' in baseline_summary and 'traffic_analysis' in ai_summary:
            for traffic_type in TrafficType:
                type_str = traffic_type.value
                if type_str in baseline_summary['traffic_analysis'] and type_str in ai_summary['traffic_analysis']:
                    traffic_types.append(type_str.capitalize())
                    baseline_qoe.append(baseline_summary['traffic_analysis'][type_str]['avg_qoe'])
                    ai_qoe.append(ai_summary['traffic_analysis'][type_str]['avg_qoe'])

        if traffic_types:
            x = np.arange(len(traffic_types))
            width = 0.35

            plt.bar(x - width/2, baseline_qoe, width, label='Baseline', alpha=0.8)
            plt.bar(x + width/2, ai_qoe, width, label='AI-Driven', alpha=0.8)

            plt.xlabel('Traffic Type')
            plt.ylabel('Average QoE Score')
            plt.title('QoE by Traffic Type')
            plt.xticks(x, traffic_types)
            plt.legend()

    def _plot_resource_utilization(self, baseline_metrics: MetricsCollector,
                                 ai_metrics: MetricsCollector) -> None:
        """Plot resource utilization comparison."""
        # Get cell metrics
        baseline_cells = []
        ai_cells = []

        for key, data in baseline_metrics.metrics_history.items():
            if key.startswith('cell_') and data:
                baseline_cells.extend([d['resource_utilization'] for d in data])

        for key, data in ai_metrics.metrics_history.items():
            if key.startswith('cell_') and data:
                ai_cells.extend([d['resource_utilization'] for d in data])

        if baseline_cells and ai_cells:
            plt.hist(baseline_cells, alpha=0.7, label='Baseline', bins=20)
            plt.hist(ai_cells, alpha=0.7, label='AI-Driven', bins=20)

            plt.xlabel('Resource Utilization')
            plt.ylabel('Frequency')
            plt.title('Resource Utilization Distribution')
            plt.legend()

    def _plot_performance_summary(self, baseline_metrics: MetricsCollector,
                                ai_metrics: MetricsCollector) -> None:
        """Plot performance summary metrics."""
        baseline_summary = baseline_metrics.get_metrics_summary()
        ai_summary = ai_metrics.get_metrics_summary()

        if not baseline_summary or not ai_summary:
            return

        metrics = ['Throughput', 'Fairness', 'QoE', 'Energy Eff.']
        baseline_values = [
            baseline_summary['network_summary']['avg_total_throughput'],
            baseline_summary['network_summary']['avg_fairness_index'],
            baseline_summary['network_summary']['avg_qoe_score'],
            baseline_summary['network_summary']['energy_efficiency']
        ]
        ai_values = [
            ai_summary['network_summary']['avg_total_throughput'],
            ai_summary['network_summary']['avg_fairness_index'],
            ai_summary['network_summary']['avg_qoe_score'],
            ai_summary['network_summary']['energy_efficiency']
        ]

        x = np.arange(len(metrics))
        width = 0.35

        plt.bar(x - width/2, baseline_values, width, label='Baseline', alpha=0.8)
        plt.bar(x + width/2, ai_values, width, label='AI-Driven', alpha=0.8)

        plt.xlabel('Metric')
        plt.ylabel('Value')
        plt.title('Performance Summary')
        plt.xticks(x, metrics, rotation=45)
        plt.legend()

    def create_time_series_plots(self, metrics: MetricsCollector,
                                title_prefix: str = "5G Simulation") -> None:
        """Create detailed time series plots."""
        network_data_list = metrics.metrics_history.get('network', [])

        if not network_data_list:
            print(f"Warning: No network data available for {title_prefix}")
            return

        network_data = pd.DataFrame(network_data_list)

        if network_data.empty:
            return

        # Throughput over time
        plt.figure(figsize=(12, 8))

        plt.subplot(2, 2, 1)
        plt.plot(network_data['timestamp'], network_data['total_throughput'], linewidth=2)
        plt.xlabel('Time (s)')
        plt.ylabel('Total Throughput (Mbps)')
        plt.title(f'{title_prefix} - Network Throughput')
        plt.grid(True, alpha=0.3)

        plt.subplot(2, 2, 2)
        plt.plot(network_data['timestamp'], network_data['average_qoe'], linewidth=2, color='orange')
        plt.xlabel('Time (s)')
        plt.ylabel('Average QoE Score')
        plt.title(f'{title_prefix} - Quality of Experience')
        plt.grid(True, alpha=0.3)

        plt.subplot(2, 2, 3)
        plt.plot(network_data['timestamp'], network_data['fairness_index'], linewidth=2, color='green')
        plt.xlabel('Time (s)')
        plt.ylabel('Fairness Index')
        plt.title(f'{title_prefix} - Fairness Index')
        plt.grid(True, alpha=0.3)

        plt.subplot(2, 2, 4)
        plt.plot(network_data['timestamp'], network_data['total_energy_consumption'],
                linewidth=2, color='red')
        plt.xlabel('Time (s)')
        plt.ylabel('Energy Consumption (W)')
        plt.title(f'{title_prefix} - Energy Consumption')
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(os.path.join(self.output_dir, f'time_series_{title_prefix.lower().replace(" ", "_")}_{timestamp}.png'),
                   dpi=300, bbox_inches='tight')
        plt.close()

    def create_user_experience_analysis(self, metrics: MetricsCollector,
                                      title_prefix: str = "User Experience") -> None:
        """Create user experience analysis plots."""
        # Collect user data
        user_data = []
        for key, data in metrics.metrics_history.items():
            if key.startswith('user_'):
                user_data.extend(data)

        if not user_data:
            return

        user_df = pd.DataFrame(user_data)

        fig = plt.figure(figsize=(15, 10))
        fig.suptitle(f'{title_prefix} - User Experience Analysis', fontsize=14, fontweight='bold')

        # QoE distribution
        plt.subplot(2, 3, 1)
        if 'qoe_score' in user_df.columns:
            plt.hist(user_df['qoe_score'], bins=20, alpha=0.7, edgecolor='black')
            plt.xlabel('QoE Score')
            plt.ylabel('Number of Users')
            plt.title('QoE Score Distribution')
            plt.grid(True, alpha=0.3)

        # Throughput vs Latency
        plt.subplot(2, 3, 2)
        if 'throughput' in user_df.columns and 'latency' in user_df.columns:
            plt.scatter(user_df['latency'], user_df['throughput'], alpha=0.6, s=50)
            plt.xlabel('Latency (ms)')
            plt.ylabel('Throughput (Mbps)')
            plt.title('Throughput vs Latency')
            plt.grid(True, alpha=0.3)

        # Traffic type performance
        plt.subplot(2, 3, 3)
        if 'traffic_type' in user_df.columns and 'qoe_score' in user_df.columns:
            traffic_qoe = user_df.groupby('traffic_type')['qoe_score'].mean()
            traffic_qoe.plot(kind='bar', alpha=0.7)
            plt.xlabel('Traffic Type')
            plt.ylabel('Average QoE Score')
            plt.title('QoE by Traffic Type')
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)

        # Signal strength vs QoE
        plt.subplot(2, 3, 4)
        if 'signal_strength' in user_df.columns and 'qoe_score' in user_df.columns:
            plt.scatter(user_df['signal_strength'], user_df['qoe_score'], alpha=0.6, s=50)
            plt.xlabel('Signal Strength (dBm)')
            plt.ylabel('QoE Score')
            plt.title('Signal Strength vs QoE')
            plt.grid(True, alpha=0.3)

        # Resource allocation distribution
        plt.subplot(2, 3, 5)
        if 'allocated_resources' in user_df.columns:
            plt.hist(user_df['allocated_resources'], bins=20, alpha=0.7, edgecolor='black')
            plt.xlabel('Allocated Resources')
            plt.ylabel('Number of Users')
            plt.title('Resource Allocation Distribution')
            plt.grid(True, alpha=0.3)

        # Packet loss vs QoE
        plt.subplot(2, 3, 6)
        if 'packet_loss' in user_df.columns and 'qoe_score' in user_df.columns:
            plt.scatter(user_df['packet_loss'], user_df['qoe_score'], alpha=0.6, s=50)
            plt.xlabel('Packet Loss Rate')
            plt.ylabel('QoE Score')
            plt.title('Packet Loss vs QoE')
            plt.grid(True, alpha=0.3)

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(os.path.join(self.output_dir, f'user_experience_{title_prefix.lower().replace(" ", "_")}_{timestamp}.png'),
                   dpi=300, bbox_inches='tight')
        plt.close()

    def create_network_topology_plot(self, cells: List, users: List[User],
                                   title: str = "Network Topology") -> None:
        """Create a plot showing network topology and user distribution."""
        plt.figure(figsize=(12, 10))

        # Plot cells
        for cell in cells:
            circle = plt.Circle((cell.position[0], cell.position[1]), cell.coverage_radius,
                              fill=False, linestyle='--', alpha=0.5, color='blue')
            plt.gca().add_patch(circle)
            plt.scatter(cell.position[0], cell.position[1], c='blue', s=200, marker='^',
                       label=f'Cell {cell.cell_id}')

        # Plot users
        connected_users = [u for u in users if u.current_cell is not None]
        disconnected_users = [u for u in users if u.current_cell is None]

        if connected_users:
            connected_positions = np.array([u.position for u in connected_users])
            plt.scatter(connected_positions[:, 0], connected_positions[:, 1],
                       c='green', s=50, alpha=0.7, label='Connected Users')

        if disconnected_users:
            disconnected_positions = np.array([u.position for u in disconnected_users])
            plt.scatter(disconnected_positions[:, 0], disconnected_positions[:, 1],
                       c='red', s=50, alpha=0.7, label='Disconnected Users')

        plt.xlabel('X Position (m)')
        plt.ylabel('Y Position (m)')
        plt.title(title)
        plt.legend()
        plt.axis('equal')
        plt.grid(True, alpha=0.3)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(os.path.join(self.output_dir, f'network_topology_{timestamp}.png'),
                   dpi=300, bbox_inches='tight')
        plt.close()

    def generate_comprehensive_report(self, baseline_metrics: MetricsCollector,
                                    ai_metrics: MetricsCollector) -> None:
        """Generate a comprehensive visual report comparing both schedulers."""
        print("Generating comprehensive visual report...")

        # Create comparison dashboard
        self.create_comparison_dashboard(baseline_metrics, ai_metrics)

        # Create individual time series plots
        self.create_time_series_plots(baseline_metrics, "Baseline Scheduler")
        self.create_time_series_plots(ai_metrics, "AI-Driven Scheduler")

        # Create user experience analysis
        self.create_user_experience_analysis(baseline_metrics, "Baseline User Experience")
        self.create_user_experience_analysis(ai_metrics, "AI-Driven User Experience")

        print(f"Visual report generated in {self.output_dir} directory")
        print("Generated files:")
        for file in os.listdir(self.output_dir):
            if file.endswith('.png'):
                print(f"  - {file}")