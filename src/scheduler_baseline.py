import numpy as np
from typing import List, Dict, Set
from .cell import Cell
from .user import User, TrafficType


class BaselineScheduler:
    """Traditional static scheduler without AI/ML adaptation."""

    def __init__(self, scheduling_algorithm: str = "round_robin"):
        self.scheduling_algorithm = scheduling_algorithm
        self.round_robin_index = 0
        self.user_priorities = self._initialize_priorities()

    def _initialize_priorities(self) -> Dict[TrafficType, int]:
        """Initialize static priorities for different traffic types."""
        return {
            TrafficType.VOICE: 4,      # Highest priority
            TrafficType.GAMING: 3,     # High priority
            TrafficType.VIDEO: 2,      # Medium priority
            TrafficType.BROWSING: 1    # Low priority
        }

    def allocate_resources(self, cell: Cell, users: List[User]) -> Dict[int, int]:
        """Allocate resources to users using baseline scheduling algorithm."""
        if not users:
            return {}

        # Filter users connected to this cell
        connected_users = [user for user in users if user.current_cell == cell]

        if not connected_users:
            return {}

        resource_allocation = {}

        if self.scheduling_algorithm == "round_robin":
            resource_allocation = self._round_robin_allocation(cell, connected_users)
        elif self.scheduling_algorithm == "priority_based":
            resource_allocation = self._priority_based_allocation(cell, connected_users)
        elif self.scheduling_algorithm == "equal_sharing":
            resource_allocation = self._equal_sharing_allocation(cell, connected_users)
        else:
            # Default to round-robin
            resource_allocation = self._round_robin_allocation(cell, connected_users)

        return resource_allocation

    def _round_robin_allocation(self, cell: Cell, users: List[User]) -> Dict[int, int]:
        """Allocate resources using round-robin scheduling."""
        allocation = {}
        available_resources = cell.available_resource_blocks
        num_users = len(users)

        if num_users == 0:
            return allocation

        # Calculate base allocation per user
        base_allocation = max(1, available_resources // num_users)
        remaining_resources = available_resources

        # Start from current round-robin index
        start_index = self.round_robin_index % num_users

        for i in range(num_users):
            user_index = (start_index + i) % num_users
            user = users[user_index]

            # Allocate resources to this user
            user_allocation = min(base_allocation, remaining_resources)
            if user_allocation > 0:
                allocation[user.user_id] = user_allocation
                remaining_resources -= user_allocation

            if remaining_resources <= 0:
                break

        # Update round-robin index for next allocation
        self.round_robin_index = (self.round_robin_index + 1) % num_users

        return allocation

    def _priority_based_allocation(self, cell: Cell, users: List[User]) -> Dict[int, int]:
        """Allocate resources based on static traffic type priorities."""
        allocation = {}
        available_resources = cell.available_resource_blocks

        # Sort users by priority (highest first)
        sorted_users = sorted(users,
                            key=lambda u: self.user_priorities.get(u.traffic_type, 1),
                            reverse=True)

        remaining_resources = available_resources

        for user in sorted_users:
            if remaining_resources <= 0:
                break

            # Allocate more resources to higher priority users
            priority = self.user_priorities.get(user.traffic_type, 1)
            priority_weight = priority / sum(self.user_priorities.values())

            user_allocation = int(available_resources * priority_weight)
            user_allocation = min(user_allocation, remaining_resources)

            if user_allocation > 0:
                allocation[user.user_id] = user_allocation
                remaining_resources -= user_allocation

        return allocation

    def _equal_sharing_allocation(self, cell: Cell, users: List[User]) -> Dict[int, int]:
        """Allocate equal resources to all users."""
        allocation = {}
        available_resources = cell.available_resource_blocks
        num_users = len(users)

        if num_users == 0:
            return allocation

        base_allocation = available_resources // num_users
        remaining_resources = available_resources

        for user in users:
            user_allocation = min(base_allocation, remaining_resources)
            if user_allocation > 0:
                allocation[user.user_id] = user_allocation
                remaining_resources -= user_allocation

            if remaining_resources <= 0:
                break

        return allocation

    def apply_allocation(self, cell: Cell, users: List[User], allocation: Dict[int, int]) -> None:
        """Apply the resource allocation to users and update cell state."""
        # First, deallocate all existing resources
        for user in users:
            if user.current_cell == cell:
                cell.deallocate_resources(user)

        # Then allocate new resources
        total_allocated = 0
        for user_id, resources in allocation.items():
            user = next((u for u in users if u.user_id == user_id), None)
            if user and user.current_cell == cell:
                success = cell.allocate_resources(user, resources)
                if success:
                    total_allocated += resources

        # Update cell's available bandwidth based on allocation
        allocated_bandwidth = (total_allocated / cell.resource_blocks) * cell.total_bandwidth
        cell.available_bandwidth = cell.total_bandwidth - allocated_bandwidth

    def get_scheduler_info(self) -> Dict:
        """Get information about the baseline scheduler."""
        return {
            'type': 'baseline',
            'algorithm': self.scheduling_algorithm,
            'user_priorities': {k.value: v for k, v in self.user_priorities.items()},
            'round_robin_index': self.round_robin_index
        }


class StaticQoSManager:
    """Manages QoS without adaptation - static thresholds and policies."""

    def __init__(self):
        self.qos_thresholds = {
            TrafficType.VOICE: {
                'min_bandwidth': 0.1,  # Mbps
                'max_latency': 10,     # ms
                'max_packet_loss': 0.01  # 1%
            },
            TrafficType.GAMING: {
                'min_bandwidth': 1.0,
                'max_latency': 25,
                'max_packet_loss': 0.05
            },
            TrafficType.VIDEO: {
                'min_bandwidth': 5.0,
                'max_latency': 50,
                'max_packet_loss': 0.1
            },
            TrafficType.BROWSING: {
                'min_bandwidth': 0.5,
                'max_latency': 100,
                'max_packet_loss': 0.5
            }
        }

    def enforce_qos(self, cell: Cell, users: List[User]) -> Dict[int, bool]:
        """Check QoS compliance for all users (static thresholds)."""
        qos_compliance = {}

        for user in users:
            if user.current_cell != cell:
                continue

            thresholds = self.qos_thresholds.get(user.traffic_type, self.qos_thresholds[TrafficType.BROWSING])

            # Calculate current metrics
            throughput = cell.calculate_throughput(user)
            latency = cell.calculate_latency(user)
            packet_loss = cell.calculate_packet_loss(user)

            # Check compliance
            bandwidth_ok = throughput >= thresholds['min_bandwidth']
            latency_ok = latency <= thresholds['max_latency']
            packet_loss_ok = packet_loss <= thresholds['max_packet_loss']

            qos_compliance[user.user_id] = bandwidth_ok and latency_ok and packet_loss_ok

        return qos_compliance

    def get_qos_info(self) -> Dict:
        """Get QoS threshold information."""
        return {
            'type': 'static',
            'thresholds': {k.value: v for k, v in self.qos_thresholds.items()}
        }