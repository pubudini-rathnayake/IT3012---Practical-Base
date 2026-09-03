# agent.py
import random
import math
from collections import deque
import heapq
from logic_engine import KnowledgeBase  # --- PRACTICAL 05: Import KB ---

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


# --- PRACTICAL 3 & 4: GOAL-BASED SEARCH AGENT ---
class SearchAgent:
    """
    Goal-Based / Planning Agent.
    Forms a complete offline plan via BFS / DFS / UCS / A*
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
        self.active_algo = 'BFS' # 'BFS' | 'DFS' | 'UCS' | 'AStar'
        
        # --- PRACTICAL 05: Initialize KB and define Safety Rules ---
        self.kb = KnowledgeBase()
        # Rule 1: TargetVisible ∧ HasDust ⇒ SafeToEngage
        self.kb.tell_rule(['TargetVisible', 'HasDust'], 'SafeToEngage')
        # Rule 2: SafeToEngage ∧ BloodseekerMissing ⇒ Retreat
        self.kb.tell_rule(['SafeToEngage', 'BloodseekerMissing'], 'Retreat')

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

    # --- PRACTICAL 4: HEURISTICS ---
    def manhattan_distance(self, pos, goal):
        """Calculates Manhattan distance: |x1 - x2| + |y1 - y2|"""
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def euclidean_distance(self, pos, goal):
        """Calculates Euclidean distance: sqrt((x1 - x2)^2 + (y1 - y2)^2)"""
        return math.sqrt((pos[0] - goal[0]) ** 2 + (pos[1] - goal[1]) ** 2)

    # --- PRACTICAL 05: Helper to fetch percepts for a specific tile ---
    def _get_tile_percepts(self, pos, percept):
        """
        Extract real-time percepts for a specific tile.
        (Stub: Map your actual game percepts to the logical strings here)
        """
        facts = []
        # Example logic (Uncomment and modify based on your actual percept dict):
        # if pos == percept.get('target_pos'): facts.append('TargetVisible')
        # if pos in percept.get('dust_tiles', []): facts.append('HasDust')
        # if percept.get('bloodseeker_missing', False): facts.append('BloodseekerMissing')
        return facts

    # --- PRACTICAL 4: A* SEARCH ---
    def astar_search(self, start, goal, width, height, walls, heuristic_type='manhattan', percept=None):
        if heuristic_type == 'euclidean':
            h_func = self.euclidean_distance
        else:
            h_func = self.manhattan_distance

        frontier = []  # Priority queue
        reached_states = set()
        
        # Initial node: (f_cost, g_cost, current_pos, path_taken)
        g_start = 0
        h_start = h_func(start, goal)
        f_start = g_start + h_start
        heapq.heappush(frontier, (f_start, g_start, start, []))

        while frontier:
            f_cost, g_cost, current_pos, path_taken = heapq.heappop(frontier)

            # Goal test
            if current_pos == goal:
                return path_taken

            # Skip if already expanded
            if current_pos in reached_states:
                continue
            reached_states.add(current_pos)

            # Expand neighbors
            for nxt, action in self._neighbours(current_pos, width, height, walls):
                if nxt not in reached_states:
                    
                    # --- PRACTICAL 05: Logical Feasibility Check ---
                    self.kb.clear_facts()
                    # Feed current percepts for this specific neighbor tile
                    for fact in self._get_tile_percepts(nxt, percept):
                        self.kb.tell_fact(fact)
                    
                    # Run Forward Chaining
                    self.kb.forward_chain()
                    
                    # If 'Retreat' is deduced, mark as Infeasible and skip
                    if 'Retreat' in self.kb.facts:
                        continue # Skip even if physically reachable
                    # -----------------------------------------------

                    g_new = g_cost + 1
                    h_new = h_func(nxt, goal)
                    f_new = g_new + h_new
                    
                    # Push new tuple: (f_new, g_new, position, new_path)
                    heapq.heappush(frontier, (f_new, g_new, nxt, path_taken + [action]))
                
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
            elif self.active_algo == 'AStar':
                # Pass percept down to A* so it can evaluate tile specific facts
                self.plan = self.astar_search(start, target, width, height, walls, heuristic_type='manhattan', percept=percept)

            if not self.plan:
                return 'Stay'

        return self.plan.pop(0)


# ==========================================
# TESTING CHECKPOINT (Step 1.1)
# ==========================================
if __name__ == "__main__":
    agent = SearchAgent()
    pos = (0, 0)
    goal = (3, 4)
    
    manhattan_result = agent.manhattan_distance(pos, goal)
    euclidean_result = agent.euclidean_distance(pos, goal)
    
    print(f"Testing Heuristics from {pos} to {goal}:")
    print(f"Manhattan Distance: {manhattan_result}")  # Expected: 7
    print(f"Euclidean Distance: {euclidean_result}")  # Expected: 5.0