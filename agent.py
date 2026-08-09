# agent.py
import random

class GreedyGridAgent:
    """Old agent from Lab 1 just in case you need it."""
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

    # --- TEMPORARY DUMMY CLASS FOR PRACTICAL 3 ---
# Just to prevent the test_suite.py import from crashing until we do Lab 3.
class SearchAgent:
    def bfs_search(self, start, goal, walls, grid_size):
        pass