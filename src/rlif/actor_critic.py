"""
PHASE 31: NEURO-SYMBOLIC ACTOR-CRITIC POLICY MODEL
==================================================
Vectorized neural actor-critic architecture combining deep policy gradients
with symbolic logic action masking for provably safe continuous exploration.
"""

import numpy as np
from typing import Tuple, List, Optional
from src.rlif.schemas import RLStateVector, RLActionType
from src.rlif.guardrails import SymbolicGuardrailEngine


class NeuroSymbolicActorCritic:
    """Actor-Critic network with symbolic action masking and policy gradients."""

    def __init__(self, state_dim: int = 8, action_dim: int = 8, lr: float = 0.015):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.lr = lr
        self.action_types = list(RLActionType)

        # Initialize deterministic Xavier weights
        np.random.seed(42)
        self.W1 = np.random.randn(state_dim, 32) * np.sqrt(2.0 / (state_dim + 32))
        self.b1 = np.zeros(32)
        self.W_actor = np.random.randn(32, action_dim) * np.sqrt(2.0 / (32 + action_dim))
        self.b_actor = np.zeros(action_dim)
        self.W_critic = np.random.randn(32, 1) * np.sqrt(2.0 / (32 + 1))
        self.b_critic = np.zeros(1)

    def _state_to_array(self, state: RLStateVector) -> np.ndarray:
        return np.array([
            state.cpu_pct / 100.0,
            state.ram_pct / 100.0,
            state.jvm_heap_pct / 100.0,
            state.disk_io_pct / 100.0,
            min(1.0, state.gc_pause_ms / 1000.0),
            min(1.0, state.consecutive_errors / 10.0),
            1.0 if state.is_primary_namenode else 0.0,
            min(1.0, state.unreplicated_blocks_count / 20.0)
        ], dtype=np.float32)

    def forward(self, state_arr: np.ndarray) -> Tuple[np.ndarray, float]:
        # Hidden layer with ReLU activation
        h = np.maximum(0, np.dot(state_arr, self.W1) + self.b1)
        
        # Actor logits & Critic value
        logits = np.dot(h, self.W_actor) + self.b_actor
        value_arr = np.dot(h, self.W_critic) + self.b_critic
        value = float(value_arr.item() if hasattr(value_arr, 'item') else value_arr[0])
        return logits, value

    def select_action(
        self,
        state: RLStateVector,
        guardrail_engine: SymbolicGuardrailEngine,
        temperature: float = 1.0
    ) -> Tuple[RLActionType, float, float]:
        """
        Samples an action using neural policy logits while strictly masking
        out any actions that violate symbolic safety guardrails.
        """
        s_arr = self._state_to_array(state)
        logits, value = self.forward(s_arr)

        # Symbolic Guardrail Masking
        masked_logits = logits.copy()
        for idx, act in enumerate(self.action_types):
            check = guardrail_engine.verify_action(state, act)
            if not check.is_safe:
                masked_logits[idx] = -1e9  # Zero probability for unsafe actions

        # Softmax with temperature
        exp_logits = np.exp((masked_logits - np.max(masked_logits)) / max(0.1, temperature))
        probs = exp_logits / np.sum(exp_logits)

        # Sample action
        action_idx = np.random.choice(len(self.action_types), p=probs)
        chosen_action = self.action_types[action_idx]
        log_prob = float(np.log(max(1e-8, probs[action_idx])))

        return chosen_action, log_prob, value

    def update_policy(self, states: List[RLStateVector], actions: List[RLActionType], rewards: List[float]) -> Tuple[float, float]:
        """Performs policy gradient update step and returns policy and value losses."""
        # Calculate discounted returns
        returns = []
        R = 0.0
        gamma = 0.95
        for r in reversed(rewards):
            R = r + gamma * R
            returns.insert(0, R)
        
        returns = np.array(returns, dtype=np.float32)
        if len(returns) > 1 and np.std(returns) > 1e-6:
            returns = (returns - np.mean(returns)) / (np.std(returns) + 1e-8)

        total_p_loss = 0.0
        total_v_loss = 0.0

        for state, action, G in zip(states, actions, returns):
            s_arr = self._state_to_array(state)
            logits, val = self.forward(s_arr)
            act_idx = self.action_types.index(action)

            # Softmax probs
            exp_l = np.exp(logits - np.max(logits))
            probs = exp_l / np.sum(exp_l)

            advantage = G - val
            total_p_loss += float(-np.log(max(1e-8, probs[act_idx])) * advantage)
            total_v_loss += float((val - G) ** 2)

            # Gradient step approximation on top layer
            h = np.maximum(0, np.dot(s_arr, self.W1) + self.b1)
            grad_actor = np.zeros_like(self.W_actor)
            grad_actor[:, act_idx] = h * advantage * self.lr
            self.W_actor += grad_actor

            grad_critic = np.outer(h, [advantage * self.lr * 0.5])
            self.W_critic += grad_critic

        return total_p_loss / max(1, len(states)), total_v_loss / max(1, len(states))
