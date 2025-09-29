import numpy as np
import random
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
from .cell import Cell
from .user import User, TrafficType


class ResourceAllocationEnv:
    """Reinforcement learning environment for resource allocation."""

    def __init__(self, cell: Cell, users: List[User]):
        self.cell = cell
        self.users = users
        self.state_size = self._calculate_state_size()
        self.action_size = self._calculate_action_size()
        self.current_state = None
        self.episode_rewards = []

    def _calculate_state_size(self) -> int:
        """Calculate the size of the state space."""
        # State includes: cell load, user count, user types, signal strengths
        num_users = len(self.users)
        return 3 + num_users * 4  # cell_load + user_count + (type + signal + req_bw + req_lat) per user

    def _calculate_action_size(self) -> int:
        """Calculate the size of the action space."""
        # Actions: allocate different amounts of resources to each user
        num_users = len(self.users)
        resource_levels = 5  # 0, 25, 50, 75, 100% of fair share
        return resource_levels ** num_users

    def get_state(self) -> np.ndarray:
        """Get current state representation."""
        state = []

        # Cell state
        state.append(self.cell.load_factor)
        state.append(len(self.cell.connected_users) / self.cell.max_users)

        # User states
        for user in self.users:
            if user.current_cell == self.cell:
                # Traffic type (one-hot encoded)
                for traffic_type in TrafficType:
                    state.append(1.0 if user.traffic_type == traffic_type else 0.0)

                # Signal strength (normalized)
                state.append(user.signal_strength / -50.0)  # Normalize to 0-1

                # Required bandwidth (normalized)
                state.append(user.required_bandwidth / 20.0)  # Normalize to 0-1

                # Required latency (normalized)
                state.append(user.required_latency / 100.0)  # Normalize to 0-1
            else:
                # User not connected - zero state
                state.extend([0.0] * 4)

        return np.array(state)

    def take_action(self, action: int) -> Tuple[np.ndarray, float, bool]:
        """Take an action and return next state, reward, done."""
        # Decode action into resource allocations
        allocations = self._decode_action(action)

        # Apply allocations
        self._apply_allocations(allocations)

        # Calculate reward
        reward = self._calculate_reward()

        # Get next state
        next_state = self.get_state()

        # Episode never ends in this continuous environment
        done = False

        return next_state, reward, done

    def _decode_action(self, action: int) -> Dict[int, int]:
        """Decode action index into resource allocations for each user."""
        allocations = {}
        users_list = list(self.users)  # Convert set to list for indexing
        num_users = len(users_list)
        resource_levels = [0, 1, 2, 5, 10]  # Resource blocks per level

        for i in range(num_users):
            level = (action // (5 ** i)) % 5
            user = users_list[i]
            allocations[user.user_id] = resource_levels[level]

        return allocations

    def _apply_allocations(self, allocations: Dict[int, int]) -> None:
        """Apply resource allocations to users."""
        # Reset all allocations first
        for user in self.users:
            if user.current_cell == self.cell:
                self.cell.deallocate_resources(user)

        # Apply new allocations
        total_allocated = 0
        for user_id, resources in allocations.items():
            user = next((u for u in self.users if u.user_id == user_id), None)
            if user and user.current_cell == self.cell and resources > 0:
                success = self.cell.allocate_resources(user, resources)
                if success:
                    total_allocated += resources

        # Update cell bandwidth
        allocated_bandwidth = (total_allocated / self.cell.resource_blocks) * self.cell.total_bandwidth
        self.cell.available_bandwidth = self.cell.total_bandwidth - allocated_bandwidth

    def _calculate_reward(self) -> float:
        """Calculate reward based on QoE and efficiency."""
        total_reward = 0.0
        connected_users = [u for u in self.users if u.current_cell == self.cell]

        if not connected_users:
            return 0.0

        for user in connected_users:
            # Calculate current metrics
            throughput = self.cell.calculate_throughput(user)
            latency = self.cell.calculate_latency(user)
            packet_loss = self.cell.calculate_packet_loss(user)

            # Calculate QoE score
            qoe_score = user.calculate_qoe_score(throughput, latency, packet_loss)

            # Reward based on QoE
            qoe_reward = qoe_score - 3.0  # Reward > 0 for QoE > 3

            # Penalty for resource waste
            resource_penalty = 0.0
            if user.allocated_resources > 0:
                efficiency = throughput / (user.allocated_resources * 0.1)  # Rough efficiency metric
                if efficiency < 0.5:  # Low efficiency penalty
                    resource_penalty = -0.5

            user_reward = qoe_reward + resource_penalty
            total_reward += user_reward

        # Fairness bonus (Jain's fairness index)
        throughputs = []
        for user in connected_users:
            throughput = self.cell.calculate_throughput(user)
            throughputs.append(throughput)

        if throughputs and sum(t**2 for t in throughputs) > 0:
            fairness_index = sum(throughputs)**2 / (len(throughputs) * sum(t**2 for t in throughputs))
            fairness_bonus = (fairness_index - 0.5) * 2.0  # Scale to -1 to 1
            total_reward += fairness_bonus

        return total_reward

    def reset(self) -> np.ndarray:
        """Reset environment to initial state."""
        self.current_state = self.get_state()
        return self.current_state


class QLearningScheduler:
    """Q-Learning based resource allocation scheduler."""

    def __init__(self, cell: Cell, users: List[User], learning_rate: float = 0.1,
                 discount_factor: float = 0.9, exploration_rate: float = 1.0):
        self.cell = cell
        self.users = users
        self.env = ResourceAllocationEnv(cell, users)

        # Q-learning parameters
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.exploration_decay = 0.995
        self.min_exploration_rate = 0.01

        # Q-table
        self.q_table = defaultdict(lambda: np.zeros(self.env.action_size))

        # Training metrics
        self.episode_rewards = []
        self.average_q_values = []

    def choose_action(self, state: np.ndarray) -> int:
        """Choose action using epsilon-greedy policy."""
        state_key = tuple(state)

        if random.random() < self.exploration_rate:
            # Explore: random action
            return random.randint(0, self.env.action_size - 1)
        else:
            # Exploit: best action
            return np.argmax(self.q_table[state_key])

    def update_q_value(self, state: np.ndarray, action: int, reward: float, next_state: np.ndarray):
        """Update Q-value using Q-learning update rule."""
        state_key = tuple(state)
        next_state_key = tuple(next_state)

        # Q-learning update
        best_next_action = np.argmax(self.q_table[next_state_key])
        td_target = reward + self.discount_factor * self.q_table[next_state_key][best_next_action]
        td_error = td_target - self.q_table[state_key][action]

        self.q_table[state_key][action] += self.learning_rate * td_error

    def train_episode(self, max_steps: int = 100) -> float:
        """Train for one episode."""
        state = self.env.reset()
        total_reward = 0.0

        for step in range(max_steps):
            action = self.choose_action(state)
            next_state, reward, done = self.env.take_action(action)

            self.update_q_value(state, action, reward, next_state)

            state = next_state
            total_reward += reward

            if done:
                break

        # Decay exploration rate
        self.exploration_rate = max(self.min_exploration_rate,
                                  self.exploration_rate * self.exploration_decay)

        self.episode_rewards.append(total_reward)
        return total_reward

    def allocate_resources(self) -> Dict[int, int]:
        """Allocate resources using learned policy (no exploration)."""
        state = self.env.get_state()
        state_key = tuple(state)

        # Choose best action (greedy)
        action = np.argmax(self.q_table[state_key])

        # Decode action to allocations
        return self.env._decode_action(action)

    def get_scheduler_info(self) -> Dict:
        """Get information about the AI scheduler."""
        return {
            'type': 'ai_q_learning',
            'learning_rate': self.learning_rate,
            'discount_factor': self.discount_factor,
            'exploration_rate': self.exploration_rate,
            'q_table_size': len(self.q_table),
            'episodes_trained': len(self.episode_rewards),
            'average_reward': np.mean(self.episode_rewards[-100:]) if self.episode_rewards else 0
        }


class AdaptiveQoSManager:
    """Adaptive QoS manager that learns from network conditions."""

    def __init__(self):
        self.qos_history = defaultdict(list)
        self.adaptive_thresholds = self._initialize_adaptive_thresholds()

    def _initialize_adaptive_thresholds(self) -> Dict[TrafficType, Dict]:
        """Initialize adaptive QoS thresholds."""
        return {
            traffic_type: {
                'bandwidth_min': 0.0,
                'bandwidth_max': 0.0,
                'latency_min': 0.0,
                'latency_max': 0.0,
                'packet_loss_min': 0.0,
                'packet_loss_max': 0.0,
                'samples': 0
            }
            for traffic_type in TrafficType
        }

    def update_thresholds(self, user: User, throughput: float, latency: float, packet_loss: float):
        """Update adaptive thresholds based on observed performance."""
        if user.traffic_type is None:
            return

        thresholds = self.adaptive_thresholds[user.traffic_type]

        # Store historical data
        self.qos_history[user.traffic_type].append({
            'throughput': throughput,
            'latency': latency,
            'packet_loss': packet_loss
        })

        # Keep only recent history (last 100 samples)
        if len(self.qos_history[user.traffic_type]) > 100:
            self.qos_history[user.traffic_type].pop(0)

        # Update adaptive thresholds
        history = self.qos_history[user.traffic_type]
        if len(history) >= 10:  # Need minimum samples
            throughputs = [h['throughput'] for h in history]
            latencies = [h['latency'] for h in history]
            packet_losses = [h['packet_loss'] for h in history]

            thresholds['bandwidth_min'] = np.percentile(throughputs, 10)  # 10th percentile
            thresholds['bandwidth_max'] = np.percentile(throughputs, 90)  # 90th percentile
            thresholds['latency_min'] = np.percentile(latencies, 10)
            thresholds['latency_max'] = np.percentile(latencies, 90)
            thresholds['packet_loss_min'] = np.percentile(packet_losses, 10)
            thresholds['packet_loss_max'] = np.percentile(packet_losses, 90)
            thresholds['samples'] = len(history)

    def get_adaptive_thresholds(self, traffic_type: TrafficType) -> Dict:
        """Get adaptive thresholds for a traffic type."""
        return self.adaptive_thresholds[traffic_type].copy()

    def enforce_adaptive_qos(self, cell: Cell, users: List[User]) -> Dict[int, bool]:
        """Enforce QoS using adaptive thresholds."""
        qos_compliance = {}

        for user in users:
            if user.current_cell != cell or user.traffic_type is None:
                continue

            thresholds = self.get_adaptive_thresholds(user.traffic_type)

            if thresholds['samples'] < 10:
                # Not enough data, use default compliance
                qos_compliance[user.user_id] = True
                continue

            # Calculate current metrics
            throughput = cell.calculate_throughput(user)
            latency = cell.calculate_latency(user)
            packet_loss = cell.calculate_packet_loss(user)

            # Check against adaptive thresholds
            bandwidth_ok = (throughput >= thresholds['bandwidth_min'] * 0.8)  # 80% of min
            latency_ok = (latency <= thresholds['latency_max'] * 1.2)        # 120% of max
            packet_loss_ok = (packet_loss <= thresholds['packet_loss_max'] * 1.2)

            qos_compliance[user.user_id] = bandwidth_ok and latency_ok and packet_loss_ok

        return qos_compliance

    def get_qos_info(self) -> Dict:
        """Get adaptive QoS information."""
        return {
            'type': 'adaptive',
            'thresholds': {k.value: v for k, v in self.adaptive_thresholds.items()},
            'history_sizes': {k.value: len(v) for k, v in self.qos_history.items()}
        }