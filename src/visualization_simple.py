import matplotlib.pyplot as plt
import numpy as np
import os
from datetime import datetime
from typing import Dict, List, Any, Optional


class SimpleVisualizer:
    """Simple visualization without pandas dependency."""

    def __init__(self, output_dir: str = "results"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # Set simple style
        plt.style.use('default')

    def create_simple_comparison(self, baseline_data: List[Dict], ai_data: List[Dict],
                                title: str = "5G Scheduler Comparison") -> None:
        """Create a simple comparison plot."""
        if not baseline_data or not ai_data:
            print("Warning: No data available for plotting")
            return

        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        fig.suptitle(title, fontsize=14, fontweight='bold')

        # Extract data
        baseline_times = [d.get('timestamp', 0) for d in baseline_data]
        baseline_throughput = [d.get('total_throughput', 0) for d in baseline_data]
        baseline_qoe = [d.get('average_qoe', 0) for d in baseline_data]
        baseline_fairness = [d.get('fairness_index', 0) for d in baseline_data]

        ai_times = [d.get('timestamp', 0) for d in ai_data]
        ai_throughput = [d.get('total_throughput', 0) for d in ai_data]
        ai_qoe = [d.get('average_qoe', 0) for d in ai_data]
        ai_fairness = [d.get('fairness_index', 0) for d in ai_data]

        # Throughput comparison
        ax1.plot(baseline_times, baseline_throughput, 'b-', label='Baseline', linewidth=2)
        ax1.plot(ai_times, ai_throughput, 'r-', label='AI-Driven', linewidth=2)
        ax1.set_xlabel('Time (s)')
        ax1.set_ylabel('Throughput (Mbps)')
        ax1.set_title('Network Throughput')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # QoE comparison
        ax2.plot(baseline_times, baseline_qoe, 'b-', label='Baseline', linewidth=2)
        ax2.plot(ai_times, ai_qoe, 'r-', label='AI-Driven', linewidth=2)
        ax2.set_xlabel('Time (s)')
        ax2.set_ylabel('QoE Score')
        ax2.set_title('Quality of Experience')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        # Fairness comparison
        ax3.plot(baseline_times, baseline_fairness, 'b-', label='Baseline', linewidth=2)
        ax3.plot(ai_times, ai_fairness, 'r-', label='AI-Driven', linewidth=2)
        ax3.set_xlabel('Time (s)')
        ax3.set_ylabel('Fairness Index')
        ax3.set_title('Fairness Index')
        ax3.legend()
        ax3.grid(True, alpha=0.3)

        # Summary statistics
        ax4.axis('off')

        # Calculate averages
        avg_baseline_throughput = np.mean(baseline_throughput) if baseline_throughput else 0
        avg_ai_throughput = np.mean(ai_throughput) if ai_throughput else 0
        avg_baseline_qoe = np.mean(baseline_qoe) if baseline_qoe else 0
        avg_ai_qoe = np.mean(ai_qoe) if ai_qoe else 0
        avg_baseline_fairness = np.mean(baseline_fairness) if baseline_fairness else 0
        avg_ai_fairness = np.mean(ai_fairness) if ai_fairness else 0

        summary_text = ".2f"".2f"".2f"".2f"".2f"".2f"
        ax4.text(0.1, 0.8, summary_text, fontsize=10, verticalalignment='top',
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue"))

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(os.path.join(self.output_dir, f'simple_comparison_{timestamp}.png'),
                   dpi=300, bbox_inches='tight')
        plt.close()

        print(f"Simple comparison plot saved as: simple_comparison_{timestamp}.png")

    def create_performance_summary(self, baseline_data: List[Dict], ai_data: List[Dict]) -> None:
        """Create a performance summary plot."""
        if not baseline_data or not ai_data:
            return

        fig, ax = plt.subplots(1, 1, figsize=(10, 6))

        # Calculate final metrics
        final_baseline = baseline_data[-1] if baseline_data else {}
        final_ai = ai_data[-1] if ai_data else {}

        metrics = ['Throughput', 'QoE', 'Fairness']
        baseline_values = [
            final_baseline.get('total_throughput', 0),
            final_baseline.get('average_qoe', 0),
            final_baseline.get('fairness_index', 0)
        ]
        ai_values = [
            final_ai.get('total_throughput', 0),
            final_ai.get('average_qoe', 0),
            final_ai.get('fairness_index', 0)
        ]

        x = np.arange(len(metrics))
        width = 0.35

        ax.bar(x - width/2, baseline_values, width, label='Baseline', alpha=0.8, color='blue')
        ax.bar(x + width/2, ai_values, width, label='AI-Driven', alpha=0.8, color='red')

        ax.set_xlabel('Performance Metric')
        ax.set_ylabel('Value')
        ax.set_title('Final Performance Comparison')
        ax.set_xticks(x)
        ax.set_xticklabels(metrics)
        ax.legend()
        ax.grid(True, alpha=0.3)

        # Add value labels on bars
        for i, (b_val, ai_val) in enumerate(zip(baseline_values, ai_values)):
            ax.text(i - width/2, b_val + 0.01, '.2f', ha='center', va='bottom', fontsize=8)
            ax.text(i + width/2, ai_val + 0.01, '.2f', ha='center', va='bottom', fontsize=8)

        plt.tight_layout()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(os.path.join(self.output_dir, f'performance_summary_{timestamp}.png'),
                   dpi=300, bbox_inches='tight')
        plt.close()

        print(f"Performance summary saved as: performance_summary_{timestamp}.png")