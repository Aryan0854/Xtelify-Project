#!/usr/bin/env python3
"""
5G Simulation Framework - Web Dashboard
A web-based interface for the 5G network simulation framework.

Usage:
    python web_app.py

Then open http://localhost:5000 in your browser.
"""

import os
import sys
import json
import threading
import time
import logging
from datetime import datetime

# Set environment variables before any GUI imports
os.environ['TK_SILENCE_DEPRECATION'] = '1'
os.environ['MPLBACKEND'] = 'Agg'

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# Set matplotlib backend to non-interactive for web app
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.ioff()  # Turn off interactive mode
except ImportError:
    pass

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.simulation_runner import SimulationRunner, SchedulerMode
from src.user import TrafficType, UserMobility

app = Flask(__name__)
CORS(app)

# Global simulation runner instance
simulation_runner = None
simulation_thread = None
is_simulation_running = False

def get_simulation_runner():
    """Get or create the global simulation runner instance."""
    global simulation_runner
    if simulation_runner is None:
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
            'ai_training_episodes': 20,
            'output_directory': 'results'
        }
        simulation_runner = SimulationRunner(config)
    return simulation_runner

@app.route('/')
def dashboard():
    """Main dashboard page."""
    return render_template('dashboard.html')

@app.route('/api/initialize', methods=['POST'])
def initialize_network():
    """Initialize the network."""
    try:
        runner = get_simulation_runner()
        runner.initialize_network()
        return jsonify({'status': 'success', 'message': 'Network initialized successfully'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/status')
def get_status():
    """Get current simulation status."""
    try:
        runner = get_simulation_runner()
        status = runner.get_network_status()
        return jsonify(status)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/switch_mode', methods=['POST'])
def switch_mode():
    """Switch between baseline and AI modes."""
    try:
        data = request.get_json()
        mode = data.get('mode', 'baseline')

        runner = get_simulation_runner()
        if mode == 'baseline':
            runner.switch_mode(SchedulerMode.BASELINE)
        elif mode == 'ai_driven':
            runner.switch_mode(SchedulerMode.AI_DRIVEN)
        else:
            return jsonify({'status': 'error', 'message': 'Invalid mode'}), 400

        return jsonify({'status': 'success', 'current_mode': runner.current_mode.value})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/run_simulation', methods=['POST'])
def run_simulation():
    """Run simulation for specified duration."""
    global simulation_thread, is_simulation_running

    try:
        data = request.get_json()
        duration = data.get('duration', 30.0)

        if is_simulation_running:
            return jsonify({'status': 'error', 'message': 'Simulation already running'}), 400

        runner = get_simulation_runner()

        def simulation_worker():
            global is_simulation_running
            is_simulation_running = True
            try:
                runner.run_simulation(duration)
            finally:
                is_simulation_running = False

        simulation_thread = threading.Thread(target=simulation_worker)
        simulation_thread.daemon = True
        simulation_thread.start()

        return jsonify({'status': 'success', 'message': f'Simulation started for {duration} seconds'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/stop_simulation', methods=['POST'])
def stop_simulation():
    """Stop the running simulation."""
    global is_simulation_running
    try:
        runner = get_simulation_runner()
        runner.stop_simulation()
        is_simulation_running = False
        return jsonify({'status': 'success', 'message': 'Simulation stopped'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/reset', methods=['POST'])
def reset_simulation():
    """Reset the simulation."""
    global simulation_runner, is_simulation_running
    try:
        if simulation_runner:
            simulation_runner.reset_simulation()
        simulation_runner = None
        is_simulation_running = False
        return jsonify({'status': 'success', 'message': 'Simulation reset'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/metrics')
def get_metrics():
    """Get current metrics data for charts."""
    try:
        runner = get_simulation_runner()
        metrics_data = runner.metrics_collector.get_metrics_for_charts()
        return jsonify(metrics_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/compare', methods=['POST'])
def run_comparison():
    """Run comparison between schedulers."""
    try:
        runner = get_simulation_runner()
        results = runner.compare_schedulers()
        return jsonify({
            'status': 'success',
            'comparison': results.get('comparison', {}),
            'baseline_summary': results.get('baseline_results', {}).get('network_summary', {}),
            'ai_summary': results.get('ai_results', {}).get('network_summary', {})
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('simulation.log'),
            logging.StreamHandler()
        ]
    )

    # Set environment variables to prevent GUI issues
    os.environ['TK_SILENCE_DEPRECATION'] = '1'
    os.environ['MPLBACKEND'] = 'Agg'

    # Ensure results directory exists
    os.makedirs('results', exist_ok=True)

    # Create templates directory if it doesn't exist
    templates_dir = os.path.join(os.path.dirname(__file__), 'templates')
    os.makedirs(templates_dir, exist_ok=True)

    logger = logging.getLogger(__name__)
    logger.info("Starting 5G Simulation Web Dashboard...")
    print("Starting 5G Simulation Web Dashboard...")
    print("Open http://localhost:5000 in your browser")
    print("Logs are being written to simulation.log")

    app.run(debug=True, host='0.0.0.0', port=5000)