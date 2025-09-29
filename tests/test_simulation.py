#!/usr/bin/env python3
"""
Unit tests for the 5G simulation framework
"""

import unittest
import sys
import os
from unittest.mock import patch, MagicMock

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from simulation_runner import SimulationRunner, SchedulerMode


class TestSimulationRunner(unittest.TestCase):
    """Test cases for SimulationRunner class."""

    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            'num_cells': 2,
            'num_users': 10,
            'simulation_duration': 5.0,
            'time_step': 1.0,
            'ai_training_episodes': 2
        }

    def test_initialization(self):
        """Test simulation runner initialization."""
        runner = SimulationRunner(self.config)
        self.assertIsInstance(runner, SimulationRunner)
        self.assertEqual(runner.config['num_cells'], 2)
        self.assertEqual(runner.config['num_users'], 10)

    def test_network_initialization(self):
        """Test network initialization."""
        runner = SimulationRunner(self.config)
        runner.initialize_network()

        self.assertEqual(len(runner.cells), 2)
        self.assertEqual(len(runner.users), 10)
        self.assertIsNotNone(runner.cells[0].position)
        self.assertIsNotNone(runner.users[0].position)

    def test_mode_switching(self):
        """Test scheduler mode switching."""
        runner = SimulationRunner(self.config)
        runner.initialize_network()

        # Start with baseline
        self.assertEqual(runner.current_mode, SchedulerMode.BASELINE)

        # Switch to AI mode
        runner.switch_mode(SchedulerMode.AI_DRIVEN)
        self.assertEqual(runner.current_mode, SchedulerMode.AI_DRIVEN)

        # Switch back
        runner.switch_mode(SchedulerMode.BASELINE)
        self.assertEqual(runner.current_mode, SchedulerMode.BASELINE)

    @patch('time.sleep')  # Mock sleep to speed up tests
    def test_simulation_run(self, mock_sleep):
        """Test simulation execution."""
        runner = SimulationRunner(self.config)
        runner.initialize_network()

        results = runner.run_simulation(2.0)
        self.assertIn('network_summary', results)
        self.assertIn('avg_total_throughput', results['network_summary'])

    def test_network_status(self):
        """Test network status retrieval."""
        runner = SimulationRunner(self.config)
        status = runner.get_network_status()

        self.assertIn('num_cells', status)
        self.assertIn('num_users', status)
        self.assertIn('current_mode', status)
        self.assertEqual(status['num_cells'], 0)  # Not initialized yet
        self.assertEqual(status['num_users'], 0)

    def test_simulation_reset(self):
        """Test simulation reset functionality."""
        runner = SimulationRunner(self.config)
        runner.initialize_network()

        # Verify network is initialized
        self.assertEqual(len(runner.cells), 2)
        self.assertEqual(len(runner.users), 10)

        # Reset
        runner.reset_simulation()

        # Verify reset
        self.assertEqual(len(runner.cells), 0)
        self.assertEqual(len(runner.users), 0)
        self.assertEqual(runner.simulation_time, 0.0)


class TestMetricsCollector(unittest.TestCase):
    """Test cases for MetricsCollector class."""

    def test_metrics_collection(self):
        """Test metrics collection functionality."""
        from metrics import MetricsCollector

        collector = MetricsCollector()
        self.assertIsInstance(collector, MetricsCollector)
        self.assertEqual(collector.current_time, 0.0)


if __name__ == '__main__':
    unittest.main()