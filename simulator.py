# simulator.py
from visual_grid_game import VisualGridHuntGame
from agent import SimpleReflexAgent
from agent import ModelBasedAgent

def run_grid_hunt():
    # Initialize the visual environment (but run it in console mode here)
    env = VisualGridHuntGame(width=10, height=10, num_food=10, num_opponents=0)
    
    # Choose which agent to test:
    # agent = SimpleReflexAgent()  
    agent = ModelBasedAgent()  

    print("=== IT3012 Lab 02 Grid Hunt Started ===")
    while not env.is_done():
        percept = env.get_percept()  # FIXED: No agent argument needed
        action = agent.sense_and_act(percept)
        env.execute_action(action)   # FIXED: No agent argument needed
        
        # FIXED: Print environment variables directly, because the percept 
        # no longer contains agent_pos due to Partial Observability
        print(f"Agent Pos: {env.agent_pos} | Wall Ahead: {percept['wall_ahead']} | Food Here: {percept['food_here']} | Score: {env.score}")

    print(f"\nGame Over! Final Score: {env.score} after {env.steps} steps.")

if __name__ == "__main__":
    run_grid_hunt()