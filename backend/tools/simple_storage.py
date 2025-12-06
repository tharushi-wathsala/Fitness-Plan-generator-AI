"""
Simple in-memory storage for workout plans when Airtable is not available.
This provides a fallback mechanism for development and testing.
"""

import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional

class SimpleWorkoutPlanStorage:
    """Simple in-memory storage for workout plans."""
    
    def __init__(self):
        self.plans = {}  # Dictionary to store plans by ID
        self.user_plans = {}  # Dictionary to store user ID -> list of plan IDs
    
    def create_plan(self, user_id: str, goal: str, generated_plan: str, safety_notes: str = "") -> Dict:
        """Create a new workout plan."""
        plan_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()
        
        plan = {
            'id': plan_id,
            'user_id': user_id,
            'goal': goal,
            'generated_plan': generated_plan,
            'safety_notes': safety_notes,
            'created_date': now
        }
        
        # Store the plan
        self.plans[plan_id] = plan
        
        # Add to user's plans
        if user_id not in self.user_plans:
            self.user_plans[user_id] = []
        self.user_plans[user_id].append(plan_id)
        
        print(f"SUCCESS Simple storage: Workout plan created {plan_id} for user {user_id}")
        return plan
    
    def get_plans_by_user(self, user_id: str) -> List[Dict]:
        """Get all workout plans for a user."""
        if user_id not in self.user_plans:
            return []
        
        plan_ids = self.user_plans[user_id]
        plans = []
        for plan_id in plan_ids:
            if plan_id in self.plans:
                plans.append(self.plans[plan_id])
        
        print(f"INFO Simple storage: Found {len(plans)} plans for user {user_id}")
        return plans
    
    def get_plan_by_id(self, plan_id: str) -> Optional[Dict]:
        """Get a specific workout plan by ID."""
        return self.plans.get(plan_id)
    
    def update_plan(self, plan_id: str, **updates) -> bool:
        """Update a workout plan."""
        if plan_id not in self.plans:
            return False
        
        for key, value in updates.items():
            if key in self.plans[plan_id]:
                self.plans[plan_id][key] = value
        
        print(f"SUCCESS Simple storage: Plan {plan_id} updated")
        return True
    
    def delete_plan(self, plan_id: str) -> bool:
        """Delete a workout plan."""
        if plan_id not in self.plans:
            return False
        
        plan = self.plans[plan_id]
        user_id = plan['user_id']
        
        # Remove from user's plans
        if user_id in self.user_plans:
            self.user_plans[user_id] = [pid for pid in self.user_plans[user_id] if pid != plan_id]
        
        # Remove the plan
        del self.plans[plan_id]
        
        print(f"SUCCESS Simple storage: Plan {plan_id} deleted")
        return True
    
    def get_stats(self) -> Dict:
        """Get storage statistics."""
        return {
            'total_plans': len(self.plans),
            'total_users': len(self.user_plans),
            'plans_by_user': {user_id: len(plan_ids) for user_id, plan_ids in self.user_plans.items()}
        }

# Global instance
_simple_storage = None

def get_simple_storage() -> SimpleWorkoutPlanStorage:
    """Get the global simple storage instance."""
    global _simple_storage
    if _simple_storage is None:
        _simple_storage = SimpleWorkoutPlanStorage()
    return _simple_storage
