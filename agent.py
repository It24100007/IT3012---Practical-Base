import random
from collections import deque
import heapq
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


class SearchAgent:
   
    def __init__(self):
        self.plan = []
        self.active_algo = 'DFS'
        # track assumed agent position internally; environment starts agent at (0, 0)
        self.agent_pos = (0, 0)
        self.last_action = None

    def sense_and_act(self, percept: dict) -> str:
        # Update internal position based on the last action executed by the agent
        if self.last_action is not None:
            x, y = self.agent_pos
            if self.last_action == 'Up':
                y = min(percept.get('grid_size', (x+1, y+1))[1] - 1, y + 1)
            elif self.last_action == 'Down':
                y = max(0, y - 1)
            elif self.last_action == 'Left':
                x = max(0, x - 1)
            elif self.last_action == 'Right':
                x = min(percept.get('grid_size', (x+1, y+1))[0] - 1, x + 1)
            self.agent_pos = (x, y)
            self.last_action = None

        # If there is no current plan, build one to the closest food pellet
        if not self.plan:
            all_food = percept.get('all_food', [])
            if not all_food:
                return 'Stay'

            # pick the closest food by Manhattan distance
            def manhattan(a, b):
                return abs(a[0] - b[0]) + abs(a[1] - b[1])

            target = min(all_food, key=lambda f: manhattan(self.agent_pos, f))

            width, height = percept.get('grid_size', (10, 10))
            walls = set(percept.get('walls', []))

            def get_neighbors(state):
                x, y = state
                neighbors = []
                moves = [((x, min(height - 1, y + 1)), 'Up'),
                         ((x, max(0, y - 1)), 'Down'),
                         ((max(0, x - 1), y), 'Left'),
                         ((min(width - 1, x + 1), y), 'Right')]
                for (nx, ny), action in moves:
                    if (nx, ny) in walls:
                        continue
                    neighbors.append(((nx, ny), action, 1))
                return neighbors

            is_goal = lambda s: s == tuple(target)

            if self.active_algo == 'BFS':
                actions, _ = SearchAgent.bfs_search(self.agent_pos, is_goal, get_neighbors)
            elif self.active_algo == 'DFS':
                actions, _ = SearchAgent.dfs_search(self.agent_pos, is_goal, get_neighbors)
            else:
                actions, _ = SearchAgent.ucs_search(self.agent_pos, is_goal, get_neighbors)

            self.plan = actions or []

        # Execute next action from the plan
        if self.plan:
            action = self.plan.pop(0)
        else:
            action = 'Stay'

        self.last_action = action
        return action

    @staticmethod
    def bfs_search(start, is_goal, get_neighbors):
        frontier = deque()
        frontier.append((start, [], 0))
        reached = set()
        reached.add(start)

        while frontier:
            state, path, cost = frontier.popleft()
            if is_goal(state):
                return path, cost
            for nbr, action, step_cost in get_neighbors(state):
                if nbr not in reached:
                    reached.add(nbr)
                    frontier.append((nbr, path + [action], cost + step_cost))
        return None, None

    @staticmethod
    def dfs_search(start, is_goal, get_neighbors):
        frontier = []
        frontier.append((start, [], 0))
        reached = set()
        reached.add(start)

        while frontier:
            state, path, cost = frontier.pop()
            if is_goal(state):
                return path, cost
            for nbr, action, step_cost in get_neighbors(state):
                if nbr not in reached:
                    reached.add(nbr)
                    frontier.append((nbr, path + [action], cost + step_cost))
        return None, None

    @staticmethod
    def ucs_search(start, is_goal, get_neighbors):
        frontier = []
        heapq.heappush(frontier, (0, start, [], 0))
        reached = {start: 0}

        while frontier:
            priority, state, path, cost = heapq.heappop(frontier)
            if is_goal(state):
                return path, cost
            if reached.get(state, float('inf')) < cost:
                continue
            for nbr, action, step_cost in get_neighbors(state):
                new_cost = cost + step_cost
                if new_cost < reached.get(nbr, float('inf')):
                    reached[nbr] = new_cost
                    heapq.heappush(frontier, (new_cost, nbr, path + [action], new_cost))
        return None, None
