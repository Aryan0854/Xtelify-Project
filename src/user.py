import numpy as np
from enum import Enum
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .cell import Cell


class TrafficType(Enum):
    VIDEO = "video"
    GAMING = "gaming"
    VOICE = "voice"
    BROWSING = "browsing"


class UserMobility(Enum):
    STATIONARY = "stationary"
    WALKING = "walking"
    DRIVING = "driving"
    HIGH_SPEED = "high_speed"


class User:
    """Represents a mobile user in the 5G network simulation."""

    def __init__(self, user_id: int, position: np.ndarray, mobility: UserMobility = UserMobility.STATIONARY):
        self.user_id = user_id
        self.position = position  # [x, y] coordinates
        self.mobility = mobility
        self.traffic_type: Optional[TrafficType] = None
        self.required_bandwidth = 0.0  # Mbps
        self.required_latency = 0.0  # ms
        self.packet_loss_tolerance = 0.0  # percentage
        self.current_cell: Optional['Cell'] = None
        self.signal_strength = 0.0  # dBm
        self.allocated_resources = 0.0  # resource blocks
        self.throughput_history: List[float] = []
        self.latency_history: List[float] = []
        self.qoe_score_history: List[float] = []

    def set_traffic_requirements(self, traffic_type: TrafficType):
        """Set QoS requirements based on traffic type."""
        self.traffic_type = traffic_type

        # Define QoS requirements for different traffic types
        requirements = {
            TrafficType.VIDEO: {
                'bandwidth': np.random.uniform(5, 20),  # 5-20 Mbps
                'latency': np.random.uniform(10, 50),   # 10-50 ms
                'packet_loss': 0.1  # 0.1%
            },
            TrafficType.GAMING: {
                'bandwidth': np.random.uniform(1, 5),   # 1-5 Mbps
                'latency': np.random.uniform(5, 25),    # 5-25 ms
                'packet_loss': 0.05  # 0.05%
            },
            TrafficType.VOICE: {
                'bandwidth': np.random.uniform(0.1, 0.5),  # 0.1-0.5 Mbps
                'latency': np.random.uniform(1, 10),       # 1-10 ms
                'packet_loss': 0.01  # 0.01%
            },
            TrafficType.BROWSING: {
                'bandwidth': np.random.uniform(0.5, 3),  # 0.5-3 Mbps
                'latency': np.random.uniform(20, 100),   # 20-100 ms
                'packet_loss': 0.5  # 0.5%
            }
        }

        req = requirements[traffic_type]
        self.required_bandwidth = req['bandwidth']
        self.required_latency = req['latency']
        self.packet_loss_tolerance = req['packet_loss']

    def update_position(self, time_step: float):
        """Update user position based on mobility pattern."""
        if self.mobility == UserMobility.STATIONARY:
            return
        elif self.mobility == UserMobility.WALKING:
            speed = np.random.uniform(1, 3)  # m/s
        elif self.mobility == UserMobility.DRIVING:
            speed = np.random.uniform(10, 30)  # m/s
        else:  # HIGH_SPEED
            speed = np.random.uniform(50, 100)  # m/s

        # Random direction change
        angle = np.random.uniform(0, 2 * np.pi)
        displacement = speed * time_step * np.array([np.cos(angle), np.sin(angle)])
        self.position += displacement

    def calculate_signal_strength(self, cell_position: np.ndarray) -> float:
        """Calculate signal strength based on distance to cell."""
        user_pos = np.array(self.position)
        distance = np.linalg.norm(user_pos - cell_position)
        # Path loss model (simplified)
        path_loss = 128.1 + 37.6 * np.log10(distance / 1000)  # in dB
        tx_power = 46  # dBm (typical 5G base station)
        self.signal_strength = tx_power - path_loss
        return self.signal_strength

    def calculate_qoe_score(self, throughput: float, latency: float, packet_loss: float) -> float:
        """Calculate Quality of Experience score based on current conditions."""
        if self.traffic_type is None:
            return 0.5

        # Normalize metrics
        bandwidth_satisfaction = min(throughput / self.required_bandwidth, 1.0)
        latency_satisfaction = max(0, 1 - (latency - 1) / (self.required_latency - 1))
        packet_loss_satisfaction = max(0, 1 - packet_loss / self.packet_loss_tolerance)

        # Weighted QoE score (MOS-like, 1-5 scale)
        weights = {
            TrafficType.VIDEO: {'bw': 0.4, 'lat': 0.4, 'pl': 0.2},
            TrafficType.GAMING: {'bw': 0.2, 'lat': 0.7, 'pl': 0.1},
            TrafficType.VOICE: {'bw': 0.3, 'lat': 0.6, 'pl': 0.1},
            TrafficType.BROWSING: {'bw': 0.5, 'lat': 0.3, 'pl': 0.2}
        }

        w = weights[self.traffic_type]
        qoe = (w['bw'] * bandwidth_satisfaction +
               w['lat'] * latency_satisfaction +
               w['pl'] * packet_loss_satisfaction)

        # Convert to 1-5 MOS scale
        mos_score = 1 + 4 * qoe
        return min(5.0, max(1.0, mos_score))

    def get_user_info(self) -> Dict:
        """Get comprehensive user information."""
        return {
            'user_id': self.user_id,
            'position': self.position.tolist(),
            'mobility': self.mobility.value,
            'traffic_type': self.traffic_type.value if self.traffic_type else None,
            'required_bandwidth': self.required_bandwidth,
            'required_latency': self.required_latency,
            'signal_strength': self.signal_strength,
            'allocated_resources': self.allocated_resources,
            'current_qoe': self.qoe_score_history[-1] if self.qoe_score_history else 0
        }