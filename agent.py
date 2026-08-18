import random
# agent.py
class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        # If standing directly on food, or just wander / move towards coordinates
        pos = percept['agent_pos']
        # Simple heuristic or fallback random sweep
        return random.choice(self.actions_pool)

class SimpleReflexAgent:
    """A Simple Reflex Agent using strict IF-THEN condition-action rules.
    No internal state/memory is stored between calls."""

    def sense_and_act(self, percept: dict) -> str:
        wall_ahead = percept.get('wall_ahead', False)
        food_here = percept.get('food_here', False)

        if food_here:
            return 'Stay'
        elif wall_ahead:
            return 'Up'
        else:
            return 'Down'

import random

class ModelBasedAgent:
    """A Model-Based Reflex Agent that maintains internal state (memory)
    of past percepts and actions."""

    def __init__(self):
        self.last_action = None
        self.tried_directions = set()
        self.steps_in_direction = 0
        self.steps_before_turn = random.randint(2, 5)

    def sense_and_act(self, percept: dict) -> str:
        wall_ahead = percept.get('wall_ahead', False)
        food_here = percept.get('food_here', False)

        if food_here:
            action = 'Stay'
            self.tried_directions.clear()
            self.steps_in_direction = 0

        elif wall_ahead or self.steps_in_direction >= self.steps_before_turn:
            if self.last_action:
                self.tried_directions.add(self.last_action)

            candidates = ['Right', 'Up', 'Left', 'Down']
            random.shuffle(candidates)
            action = next((d for d in candidates if d not in self.tried_directions), None)

            if action is None:
                self.tried_directions.clear()
                action = random.choice(['Right', 'Up', 'Left', 'Down'])

            self.steps_in_direction = 0
            self.steps_before_turn = random.randint(2, 5)

        else:
            action = self.last_action if self.last_action else random.choice(['Right', 'Up', 'Left', 'Down'])
            self.steps_in_direction += 1

        self.last_action = action
        return action