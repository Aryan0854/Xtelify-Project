import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional
from collections import defaultdict
from datetime import datetime
from .cell import Cell
from .user import User, TrafficType


class MetricsCollector:
    """Collects and analyzes performance metrics during simulation."""

    def __init__(self):
        self.metrics_history = defaultdict(list)
        self.current_time = 0.0
        self.collection_interval = 1.0  # seconds

    def collect_metrics(self, cells: List[Cell], users: List[User], time_step: float) -> None:
        """Collect metrics at current time step."""
        self.current_time += time_step

        # Collect metrics at every time step (simplified for reliability)
        # The simulation loop controls the collection frequency
        timestamp = self.current_time

        # Network-wide metrics
        network_metrics = self._calculate_network_metrics(cells, users, timestamp)
        self.metrics_history['network'].append(network_metrics)

        # Per-cell metrics
        for cell in cells:
            cell_metrics = self._calculate_cell_metrics(cell, timestamp)
            self.metrics_history[f'cell_{cell.cell_id}'].append(cell_metrics)

        # Per-user metrics
        for user in users:
            if user.current_cell is not None:
                user_metrics = self._calculate_user_metrics(user, timestamp)
                self.metrics_history[f'user_{user.user_id}'].append(user_metrics)

    def _calculate_network_metrics(self, cells: List[Cell], users: List[User], timestamp: float) -> Dict[str, Any]:
        """Calculate network-wide performance metrics."""
        total_users = len(users)
        connected_users = len([u for u in users if u.current_cell is not None])
        total_cells = len(cells)

        # Aggregate throughput
        total_throughput = 0.0
        total_energy = 0.0
        cell_loads = []

        for cell in cells:
            cell_throughput = sum(cell.calculate_throughput(user) for user in cell.connected_users)
            total_throughput += cell_throughput
            total_energy += cell.energy_consumption
            cell_loads.append(cell.load_factor)

        # Calculate fairness (Jain's fairness index)
        user_throughputs = []
        for user in users:
            if user.current_cell is not None:
                throughput = user.current_cell.calculate_throughput(user)
                user_throughputs.append(throughput)

        fairness_index = 0.0
        if user_throughputs:
            sum_throughputs = sum(user_throughputs)
            sum_squared = sum(t**2 for t in user_throughputs)
            if sum_squared > 0:
                fairness_index = (sum_throughputs ** 2) / (len(user_throughputs) * sum_squared)

        # QoE metrics
        qoe_scores = []
        for user in users:
            if user.current_cell is not None and user.qoe_score_history:
                qoe_scores.append(user.qoe_score_history[-1])

        avg_qoe = np.mean(qoe_scores) if qoe_scores else 0.0

        return {
            'timestamp': timestamp,
            'total_users': total_users,
            'connected_users': connected_users,
            'connection_ratio': connected_users / total_users if total_users > 0 else 0.0,
            'total_cells': total_cells,
            'total_throughput': total_throughput,
            'average_throughput_per_user': total_throughput / connected_users if connected_users > 0 else 0.0,
            'total_energy_consumption': total_energy,
            'average_cell_load': np.mean(cell_loads) if cell_loads else 0.0,
            'fairness_index': fairness_index,
            'average_qoe': avg_qoe,
            'qoe_distribution': {
                'excellent': len([s for s in qoe_scores if s >= 4.0]),
                'good': len([s for s in qoe_scores if 3.0 <= s < 4.0]),
                'poor': len([s for s in qoe_scores if 2.0 <= s < 3.0]),
                'bad': len([s for s in qoe_scores if s < 2.0])
            }
        }

    def _calculate_cell_metrics(self, cell: Cell, timestamp: float) -> Dict[str, Any]:
        """Calculate per-cell performance metrics."""
        connected_users = len(cell.connected_users)

        # Throughput and resource metrics
        total_throughput = sum(cell.calculate_throughput(user) for user in cell.connected_users)
        used_resources = cell.resource_blocks - cell.available_resource_blocks
        resource_utilization = used_resources / cell.resource_blocks

        # Latency and packet loss
        latencies = [cell.calculate_latency(user) for user in cell.connected_users]
        packet_losses = [cell.calculate_packet_loss(user) for user in cell.connected_users]

        avg_latency = np.mean(latencies) if latencies else 0.0
        avg_packet_loss = np.mean(packet_losses) if packet_losses else 0.0

        # QoS compliance
        qos_compliant = 0
        for user in cell.connected_users:
            throughput = cell.calculate_throughput(user)
            latency = cell.calculate_latency(user)
            packet_loss = cell.calculate_packet_loss(user)

            # Simple QoS check
            if user.traffic_type == TrafficType.VOICE:
                compliant = (throughput >= 0.1 and latency <= 10 and packet_loss <= 0.01)
            elif user.traffic_type == TrafficType.GAMING:
                compliant = (throughput >= 1.0 and latency <= 25 and packet_loss <= 0.05)
            elif user.traffic_type == TrafficType.VIDEO:
                compliant = (throughput >= 5.0 and latency <= 50 and packet_loss <= 0.1)
            else:  # BROWSING
                compliant = (throughput >= 0.5 and latency <= 100 and packet_loss <= 0.5)

            if compliant:
                qos_compliant += 1

        qos_compliance_rate = qos_compliant / connected_users if connected_users > 0 else 0.0

        return {
            'timestamp': timestamp,
            'cell_id': cell.cell_id,
            'connected_users': connected_users,
            'total_throughput': total_throughput,
            'average_throughput': total_throughput / connected_users if connected_users > 0 else 0.0,
            'resource_utilization': resource_utilization,
            'average_latency': avg_latency,
            'average_packet_loss': avg_packet_loss,
            'energy_consumption': cell.energy_consumption,
            'load_factor': cell.load_factor,
            'qos_compliance_rate': qos_compliance_rate
        }

    def _calculate_user_metrics(self, user: User, timestamp: float) -> Dict[str, Any]:
        """Calculate per-user performance metrics."""
        if user.current_cell is None:
            return {
                'timestamp': timestamp,
                'user_id': user.user_id,
                'connected': False,
                'throughput': 0.0,
                'latency': 0.0,
                'packet_loss': 0.0,
                'qoe_score': 0.0,
                'allocated_resources': 0
            }

        throughput = user.current_cell.calculate_throughput(user)
        latency = user.current_cell.calculate_latency(user)
        packet_loss = user.current_cell.calculate_packet_loss(user)
        qoe_score = user.calculate_qoe_score(throughput, latency, packet_loss)

        # Update user history
        user.throughput_history.append(throughput)
        user.latency_history.append(latency)
        user.qoe_score_history.append(qoe_score)

        return {
            'timestamp': timestamp,
            'user_id': user.user_id,
            'connected': True,
            'cell_id': user.current_cell.cell_id,
            'traffic_type': user.traffic_type.value if user.traffic_type else None,
            'position': user.position if isinstance(user.position, list) else user.position.tolist(),
            'signal_strength': user.signal_strength,
            'required_bandwidth': user.required_bandwidth,
            'required_latency': user.required_latency,
            'throughput': throughput,
            'latency': latency,
            'packet_loss': packet_loss,
            'qoe_score': qoe_score,
            'allocated_resources': user.allocated_resources,
            'bandwidth_satisfaction': min(throughput / user.required_bandwidth, 1.0) if user.required_bandwidth > 0 else 0.0,
            'latency_satisfaction': max(0, 1 - (latency - 1) / (user.required_latency - 1)) if user.required_latency > 1 else 0.0
        }

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of all collected metrics."""
        if not self.metrics_history['network']:
            return {}

        network_data = pd.DataFrame(self.metrics_history['network'])

        summary = {
            'simulation_duration': self.current_time,
            'total_measurements': len(network_data),
            'network_summary': {
                'avg_connection_ratio': network_data['connection_ratio'].mean(),
                'avg_total_throughput': network_data['total_throughput'].mean(),
                'avg_fairness_index': network_data['fairness_index'].mean(),
                'avg_qoe_score': network_data['average_qoe'].mean(),
                'peak_throughput': network_data['total_throughput'].max(),
                'min_fairness_index': network_data['fairness_index'].min(),
                'energy_efficiency': network_data['total_throughput'].mean() / network_data['total_energy_consumption'].mean() if network_data['total_energy_consumption'].mean() > 0 else 0.0
            }
        }

        # Per-traffic type analysis
        user_data = []
        for key, data in self.metrics_history.items():
            if key.startswith('user_'):
                user_data.extend(data)

        if user_data:
            user_df = pd.DataFrame(user_data)
            traffic_analysis = {}

            for traffic_type in TrafficType:
                type_data = user_df[user_df['traffic_type'] == traffic_type.value]
                if not type_data.empty:
                    traffic_analysis[traffic_type.value] = {
                        'avg_throughput': type_data['throughput'].mean(),
                        'avg_latency': type_data['latency'].mean(),
                        'avg_qoe': type_data['qoe_score'].mean(),
                        'qos_satisfaction': (type_data['qoe_score'] >= 3.0).mean()
                    }

            summary['traffic_analysis'] = traffic_analysis

        return summary

    def export_metrics_to_csv(self, filename: str) -> None:
        """Export all metrics to CSV files."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Network metrics
        if self.metrics_history['network']:
            network_df = pd.DataFrame(self.metrics_history['network'])
            network_df.to_csv(f"{filename}_network_{timestamp}.csv", index=False)

        # Cell metrics
        for key, data in self.metrics_history.items():
            if key.startswith('cell_') and data:
                cell_df = pd.DataFrame(data)
                cell_df.to_csv(f"{filename}_{key}_{timestamp}.csv", index=False)

        # User metrics
        for key, data in self.metrics_history.items():
            if key.startswith('user_') and data:
                user_df = pd.DataFrame(data)
                user_df.to_csv(f"{filename}_{key}_{timestamp}.csv", index=False)

    def get_latest_metrics(self) -> Dict[str, Any]:
        """Get the most recent metrics."""
        if not self.metrics_history['network']:
            return {}

        return {
            'network': self.metrics_history['network'][-1] if self.metrics_history['network'] else {},
            'cells': {key: data[-1] for key, data in self.metrics_history.items() if key.startswith('cell_') and data},
            'users': {key: data[-1] for key, data in self.metrics_history.items() if key.startswith('user_') and data}
        }

    def get_metrics_for_charts(self) -> Dict[str, Any]:
        """Get metrics data formatted for interactive charts."""
        if not self.metrics_history['network']:
            return {'timestamps': [], 'network': {}, 'cells': {}, 'users': {}}

        network_data = self.metrics_history['network']
        timestamps = [entry['timestamp'] for entry in network_data]

        # Network metrics
        network_metrics = {
            'total_throughput': [entry['total_throughput'] for entry in network_data],
            'average_qoe': [entry['average_qoe'] for entry in network_data],
            'fairness_index': [entry['fairness_index'] for entry in network_data],
            'connection_ratio': [entry['connection_ratio'] for entry in network_data],
            'total_energy_consumption': [entry['total_energy_consumption'] for entry in network_data]
        }

        # Cell metrics (aggregate)
        cell_data = {}
        for key, data in self.metrics_history.items():
            if key.startswith('cell_') and data:
                cell_id = key.split('_')[1]
                cell_data[cell_id] = {
                    'total_throughput': [entry['total_throughput'] for entry in data],
                    'resource_utilization': [entry['resource_utilization'] for entry in data],
                    'average_latency': [entry['average_latency'] for entry in data],
                    'qos_compliance_rate': [entry['qos_compliance_rate'] for entry in data]
                }

        # User metrics (sample of first few users for performance)
        user_data = {}
        user_keys = [key for key in self.metrics_history.keys() if key.startswith('user_')][:10]  # Limit to 10 users
        for key in user_keys:
            data = self.metrics_history[key]
            if data:
                user_id = key.split('_')[1]
                user_data[user_id] = {
                    'throughput': [entry['throughput'] for entry in data],
                    'latency': [entry['latency'] for entry in data],
                    'qoe_score': [entry['qoe_score'] for entry in data],
                    'traffic_type': data[0]['traffic_type'] if data else None
                }

        return {
            'timestamps': timestamps,
            'network': network_metrics,
            'cells': cell_data,
            'users': user_data
        }


class PerformanceAnalyzer:
    """Analyzes performance metrics and generates insights."""

    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector

    def analyze_performance_comparison(self, baseline_metrics: Dict, ai_metrics: Dict) -> Dict[str, Any]:
        """Compare performance between baseline and AI schedulers."""
        comparison = {}

        # Network-level comparison
        for metric in ['total_throughput', 'fairness_index', 'average_qoe', 'total_energy_consumption']:
            if metric in baseline_metrics and metric in ai_metrics:
                baseline_val = baseline_metrics[metric]
                ai_val = ai_metrics[metric]

                if metric in ['total_energy_consumption']:  # Lower is better
                    improvement = (baseline_val - ai_val) / baseline_val * 100
                else:  # Higher is better
                    improvement = (ai_val - baseline_val) / baseline_val * 100

                comparison[metric] = {
                    'baseline': baseline_val,
                    'ai': ai_val,
                    'improvement_percent': improvement
                }

        # QoE distribution comparison
        if 'qoe_distribution' in baseline_metrics and 'qoe_distribution' in ai_metrics:
            comparison['qoe_distribution'] = {
                'baseline': baseline_metrics['qoe_distribution'],
                'ai': ai_metrics['qoe_distribution']
            }

        return comparison

    def generate_performance_report(self) -> str:
        """Generate a comprehensive performance report."""
        summary = self.metrics_collector.get_metrics_summary()

        if not summary:
            return "No metrics data available."

        report = f"""
5G Network Simulation Performance Report
=======================================

Simulation Duration: {summary['simulation_duration']:.1f} seconds
Total Measurements: {summary['total_measurements']}

Network Performance Summary:
---------------------------
Average Connection Ratio: {summary['network_summary']['avg_connection_ratio']:.3f}
Average Total Throughput: {summary['network_summary']['avg_total_throughput']:.2f} Mbps
Peak Throughput: {summary['network_summary']['peak_throughput']:.2f} Mbps
Average Fairness Index: {summary['network_summary']['avg_fairness_index']:.3f}
Average QoE Score: {summary['network_summary']['avg_qoe_score']:.2f}
Energy Efficiency: {summary['network_summary']['energy_efficiency']:.4f} Mbps/Watt

Traffic Type Analysis:
--------------------
"""

        if 'traffic_analysis' in summary:
            for traffic_type, metrics in summary['traffic_analysis'].items():
                report += f"""
{traffic_type.upper()}:
  - Average Throughput: {metrics['avg_throughput']:.2f} Mbps
  - Average Latency: {metrics['avg_latency']:.1f} ms
  - Average QoE: {metrics['avg_qoe']:.2f}
  - QoS Satisfaction: {metrics['qos_satisfaction']:.1%}"""

        return report