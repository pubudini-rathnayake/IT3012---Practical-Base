# agent.py
import random
from collections import deque
import heapq

class GreedyGridAgent:
   
    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        return random.choice(self.actions_pool)

#simple reflex agent
class SimpleReflexAgent:

    def sense_and_act(self, percept: dict) -> str:
        # Condition-Action Rules (IF-THEN)
        if percept['food_here']:
            return 'Up'  # Arbitrary action if standing on food
        elif percept['wall_ahead']:
            return 'Left'  # Turn left if wall is ahead
        else:
            return 'Right'  # Default: move forward

#model based agent
class ModelBasedAgent:
    
    def __init__(self):
        # Internal State (Memory)
        self.last_action = None

    def sense_and_act(self, percept: dict) -> str:
        # Transition model: If we see a wall, we must change direction.
        # Check memory to avoid repeating the same turn and getting stuck in a loop.
        if percept['wall_ahead']:
            if self.last_action == 'Left':
                action = 'Right'  # Try turning right instead
            elif self.last_action == 'Right':
                action = 'Up'     # Try going Up
            else:
                action = 'Left'   # Default first turn
        elif percept['food_here']:
            action = 'Up'
        else:
            # If no wall ahead, keep moving in the same direction
            action = self.last_action if self.last_action in ['Up', 'Down', 'Left', 'Right'] else 'Right'
            
        # Update memory for the next cycle
        self.last_action = action
        return action


# --- PRACTICAL 3: GOAL-BASED SEARCH AGENT ---
class SearchAgent:
    """
    Goal-Based / Planning Agent.
    Forms a complete offline plan via BFS / DFS / UCS
    before executing the first physical action.
    """

    # 4-connected grid moves: (dx, dy, action_name)
    _MOVES = [
        (0, 1, 'Up'),
        (0, -1, 'Down'),
        (-1, 0, 'Left'),
        (1, 0, 'Right'),
    ]

    def __init__(self):
        self.plan = []          # queue of actions to execute
        self.active_algo = 'BFS' # 'BFS' | 'DFS' | 'UCS'

    @staticmethod
    def _reconstruct(parent, goal):
        actions = []
        node = goal
        while node in parent:                 # walk back to the start
            prev, action = parent[node]
            actions.append(action)
            node = prev
        actions.reverse()
        return actions

    def _neighbours(self, pos, width, height, walls):
        x, y = pos
        for dx, dy, action in self._MOVES:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in walls:
                yield (nx, ny), action

    # --- Breadth-First Search ---
    def bfs_search(self, start, goal, width, height, walls):
        frontier = deque([start])
        reached  = {start: None}
        parent   = {}

        while frontier:
            current = frontier.popleft()
            if current == goal:
                return self._reconstruct(parent, current)

            for nxt, action in self._neighbours(current, width, height, walls):
                if nxt not in reached:
                    reached[nxt] = current
                    parent[nxt]  = (current, action)
                    frontier.append(nxt)
        return None

    # --- Depth-First Search ---
    def dfs_search(self, start, goal, width, height, walls):
        frontier = [start]
        reached  = {start: None}
        parent   = {}

        while frontier:
            current = frontier.pop()
            if current == goal:
                return self._reconstruct(parent, current)

            for nxt, action in self._neighbours(current, width, height, walls):
                if nxt not in reached:
                    reached[nxt] = current
                    parent[nxt]  = (current, action)
                    frontier.append(nxt)
        return None

    # --- Uniform-Cost Search ---
    def ucs_search(self, start, goal, width, height, walls):
        counter  = 0
        frontier = []
        heapq.heappush(frontier, (0, counter, start))
        best_cost = {start: 0}
        parent    = {}

        while frontier:
            cost, _, current = heapq.heappop(frontier)

            if current == goal:
                return self._reconstruct(parent, current)

            for nxt, action in self._neighbours(current, width, height, walls):
                new_cost = cost + 1
                if nxt not in best_cost or new_cost < best_cost[nxt]:
                    best_cost[nxt] = new_cost
                    counter += 1
                    heapq.heappush(frontier, (new_cost, counter, nxt))
                    parent[nxt] = (current, action)
        return None

    @staticmethod
    def _closest_food(agent_pos, food_list):
        return min(food_list, key=lambda f: abs(f[0]-agent_pos[0]) + abs(f[1]-agent_pos[1]))

    # --- Main sense-act loop ---
    def sense_and_act(self, percept):
        if not self.plan:
            start         = percept['agent_pos']
            width, height = percept['grid_size']
            walls         = set(percept['walls'])
            foods         = percept['all_food']

            if not foods:
                return 'Stay' # Nothing to chase

            target = self._closest_food(start, foods)

            if self.active_algo == 'BFS':
                self.plan = self.bfs_search(start, target, width, height, walls)
            elif self.active_algo == 'DFS':
                self.plan = self.dfs_search(start, target, width, height, walls)
            elif self.active_algo == 'UCS':
                self.plan = self.ucs_search(start, target, width, height, walls)

            if not self.plan:
                return 'Stay'

        return self.plan.pop(0)