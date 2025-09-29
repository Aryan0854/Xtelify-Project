import numpy as np
from typing import Dict, List, Optional
from enum import Enum
from .user import TrafficType, User


class TrafficPattern(Enum):
    CONSTANT = "constant"
    BURSTY = "bursty"
    PERIODIC = "periodic"
    RANDOM = "random"


class TrafficGenerator:
    """Generates realistic network traffic patterns for different applications."""

    def __init__(self):
        self.traffic_profiles = self._initialize_traffic_profiles()

    def _initialize_traffic_profiles(self) -> Dict[TrafficType, Dict]:
        """Initialize traffic profiles for different application types."""
        return {
            TrafficType.VIDEO: {
                'packet_size_mean': 1200,  # bytes
                'packet_size_std': 400,
                'inter_arrival_mean': 0.008,  # seconds (125 packets/sec for 10Mbps video)
                'inter_arrival_std': 0.004,
                'burst_probability': 0.3,
                'burst_length_mean': 10,
                'burst_length_std': 3,
                'pattern': TrafficPattern.BURSTY
            },
            TrafficType.GAMING: {
                'packet_size_mean': 200,  # bytes
                'packet_size_std': 50,
                'inter_arrival_mean': 0.02,  # seconds (50 packets/sec)
                'inter_arrival_std': 0.01,
                'burst_probability': 0.1,
                'burst_length_mean': 5,
                'burst_length_std': 2,
                'pattern': TrafficPattern.PERIODIC
            },
            TrafficType.VOICE: {
                'packet_size_mean': 160,  # bytes (20ms G.711 frame)
                'packet_size_std': 20,
                'inter_arrival_mean': 0.02,  # seconds (50 packets/sec)
                'inter_arrival_std': 0.001,
                'burst_probability': 0.0,
                'burst_length_mean': 1,
                'burst_length_std': 0,
                'pattern': TrafficPattern.CONSTANT
            },
            TrafficType.BROWSING: {
                'packet_size_mean': 800,  # bytes
                'packet_size_std': 600,
                'inter_arrival_mean': 0.1,  # seconds (10 packets/sec)
                'inter_arrival_std': 0.05,
                'burst_probability': 0.7,
                'burst_length_mean': 15,
                'burst_length_std': 5,
                'pattern': TrafficPattern.BURSTY
            }
        }

    def generate_traffic_load(self, traffic_type: TrafficType, duration: float,
                                time_step: float = 0.1) -> Dict[str, List[float]]:
        """Generate traffic load over time for a specific traffic type."""
        profile = self.traffic_profiles[traffic_type]
        num_steps = int(duration / time_step)

        timestamps = []
        packet_sizes = []
        inter_arrivals = []

        current_time = 0.0
        burst_remaining = 0

        for step in range(num_steps):
            timestamps.append(current_time)

            # Determine if we're in a burst
            if burst_remaining > 0:
                burst_remaining -= 1
                # During burst, reduce inter-arrival time
                inter_arrival = np.random.exponential(profile['inter_arrival_mean'] * 0.5)
            else:
                # Check if we should start a burst
                if np.random.random() < profile['burst_probability']:
                    burst_remaining = int(np.random.normal(
                        profile['burst_length_mean'],
                        profile['burst_length_std']
                    ))
                    burst_remaining = max(1, burst_remaining)
                    inter_arrival = np.random.exponential(profile['inter_arrival_mean'] * 0.5)
                else:
                    inter_arrival = np.random.exponential(profile['inter_arrival_mean'])

            # Generate packet size
            packet_size = np.random.normal(profile['packet_size_mean'], profile['packet_size_std'])
            packet_size = max(64, packet_size)  # Minimum Ethernet frame size

            packet_sizes.append(packet_size)
            inter_arrivals.append(inter_arrival)

            current_time += time_step

        # Calculate data rate (Mbps)
        data_rates = []
        for i, packet_size in enumerate(packet_sizes):
            if i > 0:
                time_diff = timestamps[i] - timestamps[i-1]
                rate_mbps = (packet_size * 8) / (time_diff * 1e6) if time_diff > 0 else 0
                data_rates.append(rate_mbps)
            else:
                data_rates.append(0.0)

        return {
            'timestamps': timestamps,
            'packet_sizes': packet_sizes,
            'inter_arrivals': inter_arrivals,
            'data_rates': data_rates
        }

    def generate_user_traffic_mix(self, users: List[User], duration: float,
                                traffic_distribution: Optional[Dict[TrafficType, float]] = None) -> Dict[int, Dict]:
        """Generate traffic for multiple users with specified distribution."""
        if traffic_distribution is None:
            # Default distribution
            traffic_distribution = {
                TrafficType.VIDEO: 0.3,
                TrafficType.GAMING: 0.2,
                TrafficType.VOICE: 0.2,
                TrafficType.BROWSING: 0.3
            }

        user_traffic = {}

        for user in users:
            # Assign traffic type based on distribution
            rand_val = np.random.random()
            cumulative_prob = 0.0

            for traffic_type, probability in traffic_distribution.items():
                cumulative_prob += probability
                if rand_val <= cumulative_prob:
                    user.set_traffic_requirements(traffic_type)
                    traffic_data = self.generate_traffic_load(traffic_type, duration)
                    user_traffic[user.user_id] = {
                        'traffic_type': traffic_type,
                        'traffic_data': traffic_data
                    }
                    break

        return user_traffic


class NetworkLoadGenerator:
    """Generates overall network load patterns."""

    def __init__(self):
        self.load_patterns = {
            'low': {'peak_multiplier': 0.3, 'variability': 0.1},
            'medium': {'peak_multiplier': 0.7, 'variability': 0.3},
            'high': {'peak_multiplier': 1.2, 'variability': 0.5},
            'peak': {'peak_multiplier': 2.0, 'variability': 0.8}
        }

    def generate_load_pattern(self, pattern_type: str, duration: float,
                             time_step: float = 1.0) -> Dict[str, List[float]]:
        """Generate a network load pattern over time."""
        if pattern_type not in self.load_patterns:
            pattern_type = 'medium'

        pattern = self.load_patterns[pattern_type]
        num_steps = int(duration / time_step)

        timestamps = []
        load_factors = []

        for i in range(num_steps):
            t = i * time_step
            timestamps.append(t)

            # Base sinusoidal pattern (daily cycle)
            base_load = 0.5 + 0.3 * np.sin(2 * np.pi * t / (24 * 3600))  # Daily cycle

            # Add variability
            variability = np.random.normal(0, pattern['variability'])
            load_factor = base_load + variability

            # Apply peak multiplier
            load_factor *= pattern['peak_multiplier']

            # Ensure bounds
            load_factor = np.clip(load_factor, 0.1, 1.0)
            load_factors.append(load_factor)

        return {
            'timestamps': timestamps,
            'load_factors': load_factors
        }

    def generate_user_arrival_pattern(self, num_users: int, duration: float,
                                    arrival_rate: float = 1.0) -> List[float]:
        """Generate user arrival times following Poisson process."""
        # Poisson process for user arrivals
        arrival_times = []
        current_time = 0.0

        while current_time < duration and len(arrival_times) < num_users:
            # Exponential inter-arrival times
            inter_arrival = np.random.exponential(1.0 / arrival_rate)
            current_time += inter_arrival
            if current_time < duration:
                arrival_times.append(current_time)

        return arrival_times[:num_users]