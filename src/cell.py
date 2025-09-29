import numpy as np
from typing import List, Dict, Set
from .user import User


class Cell:
    """Represents a 5G base station (gNB) in the network."""

    def __init__(self, cell_id: int, position: np.ndarray, coverage_radius: float = 1000.0):
        self.cell_id = cell_id
        self.position = position  # [x, y] coordinates
        self.coverage_radius = coverage_radius  # meters
        self.connected_users: Set[User] = set()
        self.total_bandwidth = 100.0  # MHz (total available bandwidth)
        self.available_bandwidth = self.total_bandwidth
        self.max_users = 100  # maximum concurrent users
        self.frequency_bands = [3.5e9, 28e9]  # GHz (sub-6 and mmWave)
        self.transmit_power = 46.0  # dBm
        self.resource_blocks = 100  # total resource blocks available
        self.available_resource_blocks = self.resource_blocks
        self.energy_consumption = 0.0  # Watts
        self.load_factor = 0.0  # 0-1 scale

    def is_user_in_coverage(self, user: User) -> bool:
        """Check if a user is within the cell's coverage area."""
        user_pos = np.array(user.position)
        distance = np.linalg.norm(user_pos - self.position)
        return distance <= self.coverage_radius

    def add_user(self, user: User) -> bool:
        """Add a user to the cell if capacity allows."""
        if len(self.connected_users) >= self.max_users:
            return False

        if user not in self.connected_users:
            self.connected_users.add(user)
            user.current_cell = self
            self.update_load_factor()
            return True
        return False

    def remove_user(self, user: User) -> bool:
        """Remove a user from the cell."""
        if user in self.connected_users:
            self.connected_users.remove(user)
            user.current_cell = None
            self.update_load_factor()
            return True
        return False

    def allocate_resources(self, user: User, resource_blocks: int) -> bool:
        """Allocate resource blocks to a user."""
        if self.available_resource_blocks >= resource_blocks:
            user.allocated_resources = resource_blocks
            self.available_resource_blocks -= resource_blocks
            self.update_load_factor()
            return True
        return False

    def deallocate_resources(self, user: User) -> None:
        """Deallocate resources from a user."""
        self.available_resource_blocks += user.allocated_resources
        user.allocated_resources = 0
        self.update_load_factor()

    def update_load_factor(self) -> None:
        """Update the cell's load factor based on resource utilization."""
        used_resources = self.resource_blocks - self.available_resource_blocks
        self.load_factor = used_resources / self.resource_blocks

        # Update energy consumption based on load
        base_power = 100.0  # Watts (idle power)
        load_power = 500.0 * self.load_factor  # Watts (load-dependent power)
        self.energy_consumption = base_power + load_power

    def calculate_throughput(self, user: User) -> float:
        """Calculate achievable throughput for a user based on signal strength and allocation."""
        if user.allocated_resources == 0:
            return 0.0

        # Signal-to-noise ratio calculation (simplified)
        noise_power = -174  # dBm/Hz
        bandwidth_per_rb = self.total_bandwidth * 1e6 / self.resource_blocks  # Hz per RB
        noise_figure = 5  # dB

        snr = user.signal_strength - noise_power - 10 * np.log10(bandwidth_per_rb) - noise_figure

        # Shannon capacity formula (simplified)
        if snr > 0:
            spectral_efficiency = np.log2(1 + 10**(snr/10))
            user_throughput = spectral_efficiency * bandwidth_per_rb * user.allocated_resources / 1e6  # Mbps
        else:
            user_throughput = 0.1  # Minimum throughput

        return max(0.1, user_throughput)

    def calculate_latency(self, user: User) -> float:
        """Calculate latency for a user based on load and distance."""
        base_latency = 1.0  # ms (processing delay)
        user_pos = np.array(user.position)
        cell_pos = np.array(self.position)
        propagation_delay = np.linalg.norm(user_pos - cell_pos) / 3e8 * 1000  # ms
        queuing_delay = 5.0 * self.load_factor  # ms (increases with load)

        total_latency = base_latency + propagation_delay + queuing_delay
        return total_latency

    def calculate_packet_loss(self, user: User) -> float:
        """Calculate packet loss rate based on signal quality and load."""
        # Packet loss increases with distance and load
        user_pos = np.array(user.position)
        distance_factor = np.linalg.norm(user_pos - self.position) / self.coverage_radius
        load_factor = self.load_factor

        base_loss = 0.001  # 0.1% base packet loss
        distance_loss = 0.01 * distance_factor  # up to 1% additional loss
        load_loss = 0.05 * load_factor  # up to 5% additional loss

        total_loss = base_loss + distance_loss + load_loss
        return min(0.1, total_loss)  # Cap at 10%

    def get_cell_info(self) -> Dict:
        """Get comprehensive cell information."""
        return {
            'cell_id': self.cell_id,
            'position': self.position.tolist(),
            'coverage_radius': self.coverage_radius,
            'connected_users': len(self.connected_users),
            'total_bandwidth': self.total_bandwidth,
            'available_bandwidth': self.available_bandwidth,
            'resource_blocks': self.resource_blocks,
            'available_resource_blocks': self.available_resource_blocks,
            'load_factor': self.load_factor,
            'energy_consumption': self.energy_consumption,
            'max_users': self.max_users
        }

    def get_connected_users_info(self) -> List[Dict]:
        """Get information about all connected users."""
        users_info = []
        for user in self.connected_users:
            user_info = user.get_user_info()
            user_info.update({
                'throughput': self.calculate_throughput(user),
                'latency': self.calculate_latency(user),
                'packet_loss': self.calculate_packet_loss(user)
            })
            users_info.append(user_info)
        return users_info