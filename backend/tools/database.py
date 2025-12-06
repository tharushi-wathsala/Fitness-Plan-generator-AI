"""
Database client for external data source integrations.
Handles all communication with Airtable and other data sources.
"""

import os
from typing import List, Dict, Optional
from airtable import Airtable
import json
from datetime import datetime

class DatabaseClient:
    """Centralized client for database operations."""
    
    def __init__(self):
        self.airtable_api_key = os.getenv('AIRTABLE_API_KEY')
        self.airtable_base_id = os.getenv('AIRTABLE_BASE_ID')
        self.airtable_table = os.getenv('AIRTABLE_TABLE_NAME') or 'Exercises'
        self.require_airtable = (os.getenv('REQUIRE_AIRTABLE', 'false').lower() == 'true')
        self._airtable_init_error: Optional[str] = None
        
        # Initialize Airtable client if credentials are available
        if self.airtable_api_key and self.airtable_base_id:
            try:
                self.airtable = Airtable(
                    self.airtable_base_id,
                    self.airtable_table,
                    self.airtable_api_key
                )
                # Probe connectivity with a lightweight call
                try:
                    _ = self.airtable.get_all(maxRecords=1)
                    self.airtable_available = True
                except Exception as probe_err:
                    self._airtable_init_error = f"probe_failed: {probe_err}"
                    print(f"Warning: Airtable probe failed for table '{self.airtable_table}': {probe_err}")
                    self.airtable_available = False
            except Exception as e:
                self._airtable_init_error = f"init_failed: {e}"
                print(f"Warning: Airtable initialization failed: {e}")
                self.airtable = None
                self.airtable_available = False
        else:
            missing = []
            if not self.airtable_api_key:
                missing.append('AIRTABLE_API_KEY')
            if not self.airtable_base_id:
                missing.append('AIRTABLE_BASE_ID')
            self._airtable_init_error = f"missing_env: {', '.join(missing)}"
            self.airtable = None
            self.airtable_available = False
        
        # Cache for exercise data
        self.exercise_cache = None
    
    def get_fallback_exercises(self) -> List[Dict]:
        """Fallback exercise list in case Airtable is unavailable."""
        return [
            {
                'name': 'Push-ups',
                'category': 'Strength',
                'muscle_groups': 'Chest, Shoulders, Triceps',
                'equipment': 'Bodyweight',
                'difficulty': 'Beginner',
                'instructions': 'Start in plank position, lower body to ground, push back up',
                'sets_reps': '3 sets of 8-12 reps',
                'notes': 'Great for building upper body strength'
            },
            {
                'name': 'Squats',
                'category': 'Strength',
                'muscle_groups': 'Quadriceps, Glutes, Hamstrings',
                'equipment': 'Bodyweight',
                'difficulty': 'Beginner',
                'instructions': 'Stand with feet shoulder-width apart, lower down as if sitting in chair, return to standing',
                'sets_reps': '3 sets of 10-15 reps',
                'notes': 'Fundamental lower body exercise'
            },
            {
                'name': 'Plank',
                'category': 'Core',
                'muscle_groups': 'Core, Shoulders',
                'equipment': 'Bodyweight',
                'difficulty': 'Beginner',
                'instructions': 'Hold plank position with straight body line',
                'sets_reps': '3 sets of 30-60 seconds',
                'notes': 'Excellent for core stability'
            },
            {
                'name': 'Lunges',
                'category': 'Strength',
                'muscle_groups': 'Quadriceps, Glutes, Hamstrings',
                'equipment': 'Bodyweight',
                'difficulty': 'Beginner',
                'instructions': 'Step forward into lunge position, lower back knee toward ground, return to start',
                'sets_reps': '3 sets of 8-12 reps per leg',
                'notes': 'Great for single-leg strength'
            },
            {
                'name': 'Mountain Climbers',
                'category': 'Cardio',
                'muscle_groups': 'Full Body',
                'equipment': 'Bodyweight',
                'difficulty': 'Intermediate',
                'instructions': 'Start in plank, alternate bringing knees to chest quickly',
                'sets_reps': '3 sets of 30-60 seconds',
                'notes': 'High-intensity cardio exercise'
            },
            {
                'name': 'Burpees',
                'category': 'Cardio',
                'muscle_groups': 'Full Body',
                'equipment': 'Bodyweight',
                'difficulty': 'Intermediate',
                'instructions': 'Start standing, drop to push-up position, do push-up, jump feet to hands, jump up',
                'sets_reps': '3 sets of 5-10 reps',
                'notes': 'High-intensity full body exercise'
            },
            {
                'name': 'Pull-ups',
                'category': 'Strength',
                'muscle_groups': 'Back, Biceps, Shoulders',
                'equipment': 'Pull-up Bar',
                'difficulty': 'Intermediate',
                'instructions': 'Hang from bar, pull body up until chin over bar, lower with control',
                'sets_reps': '3 sets of 3-8 reps',
                'notes': 'Excellent for upper body strength'
            },
            {
                'name': 'Deadlifts',
                'category': 'Strength',
                'muscle_groups': 'Hamstrings, Glutes, Back, Core',
                'equipment': 'Barbell',
                'difficulty': 'Intermediate',
                'instructions': 'Stand with feet hip-width apart, hold bar, hinge at hips, lower bar along legs, return to standing',
                'sets_reps': '3 sets of 5-8 reps',
                'notes': 'Compound movement for posterior chain'
            }
        ]
    
    def get_all_exercises(self) -> List[Dict]:
        """Get all exercises from Airtable or fallback list (unless REQUIRE_AIRTABLE=true)."""
        if self.exercise_cache is not None:
            return self.exercise_cache
        
        if self.airtable_available:
            try:
                records = self.airtable.get_all()
                exercises = []
                
                for record in records:
                    fields = record['fields']
                    exercise = {
                        'name': fields.get('Name', ''),
                        'category': fields.get('Category', ''),
                        'muscle_groups': fields.get('Muscle Groups', ''),
                        'equipment': fields.get('Equipment', ''),
                        'difficulty': fields.get('Difficulty', ''),
                        'instructions': fields.get('Instructions', ''),
                        'sets_reps': fields.get('Sets/Reps', ''),
                        'notes': fields.get('Notes', '')
                    }
                    exercises.append(exercise)
                
                self.exercise_cache = exercises
                return exercises
                
            except Exception as e:
                print(f"Error fetching from Airtable table '{self.airtable_table}': {e}")
                if self.require_airtable:
                    raise Exception(f"Airtable required but fetch failed: {e}")
                exercises = self.get_fallback_exercises()
                self.exercise_cache = exercises
                return exercises
        else:
            msg = f"Airtable unavailable ({self._airtable_init_error})"
            print(msg)
            if self.require_airtable:
                raise Exception(msg)
            exercises = self.get_fallback_exercises()
            self.exercise_cache = exercises
            return exercises

    def airtable_health(self) -> Dict:
        """Return diagnostic information about Airtable connectivity."""
        return {
            'available': self.airtable_available,
            'table': self.airtable_table,
            'base_id': 'set' if bool(self.airtable_base_id) else 'missing',
            'api_key': 'set' if bool(self.airtable_api_key) else 'missing',
            'init_error': self._airtable_init_error,
            'require_airtable': self.require_airtable,
        }
    
    def get_exercises_by_equipment(self, equipment: str) -> List[Dict]:
        """Get exercises filtered by equipment type."""
        all_exercises = self.get_all_exercises()
        return [ex for ex in all_exercises if ex['equipment'].lower() == equipment.lower()]
    
    def get_exercises_by_category(self, category: str) -> List[Dict]:
        """Get exercises filtered by category."""
        all_exercises = self.get_all_exercises()
        return [ex for ex in all_exercises if ex['category'].lower() == category.lower()]
    
    def get_exercises_by_difficulty(self, difficulty: str) -> List[Dict]:
        """Get exercises filtered by difficulty level."""
        all_exercises = self.get_all_exercises()
        return [ex for ex in all_exercises if ex['difficulty'].lower() == difficulty.lower()]
    
    def save_workout_plan(self, user_goal: str, plan: str, safety_notes: str) -> bool:
        """
        Save a workout plan to the database.
        
        Args:
            user_goal: The user's fitness goal
            plan: The generated workout plan
            safety_notes: Safety recommendations
            
        Returns:
            bool: True if saved successfully, False otherwise
        """
        try:
            # In a real implementation, this would save to a database
            # For now, we'll just log the data
            workout_data = {
                'timestamp': datetime.now().isoformat(),
                'user_goal': user_goal,
                'plan': plan,
                'safety_notes': safety_notes
            }
            
            # Log to console (in production, save to database)
            print(f"Workout plan saved: {json.dumps(workout_data, indent=2)}")
            return True
            
        except Exception as e:
            print(f"Error saving workout plan: {e}")
            return False
    
    def save_progress_evaluation(self, progress_data: str, evaluation: str, recommendations: str) -> bool:
        """
        Save a progress evaluation to the database.
        
        Args:
            progress_data: The user's progress input
            evaluation: The AI's evaluation
            recommendations: The AI's recommendations
            
        Returns:
            bool: True if saved successfully, False otherwise
        """
        try:
            # In a real implementation, this would save to a database
            # For now, we'll just log the data
            evaluation_data = {
                'timestamp': datetime.now().isoformat(),
                'progress_data': progress_data,
                'evaluation': evaluation,
                'recommendations': recommendations
            }
            
            # Log to console (in production, save to database)
            print(f"Progress evaluation saved: {json.dumps(evaluation_data, indent=2)}")
            return True
            
        except Exception as e:
            print(f"Error saving progress evaluation: {e}")
            return False

# Global instance for easy access
_database_client = None

def get_database_client() -> DatabaseClient:
    """Get the global database client instance."""
    global _database_client
    if _database_client is None:
        _database_client = DatabaseClient()
    return _database_client

# Convenience functions
def get_all_exercises() -> List[Dict]:
    """Get all exercises from the database."""
    client = get_database_client()
    return client.get_all_exercises()

def get_exercises_by_equipment(equipment: str) -> List[Dict]:
    """Get exercises filtered by equipment type."""
    client = get_database_client()
    return client.get_exercises_by_equipment(equipment)

def get_exercises_by_category(category: str) -> List[Dict]:
    """Get exercises filtered by category."""
    client = get_database_client()
    return client.get_exercises_by_category(category)

def get_exercises_by_difficulty(difficulty: str) -> List[Dict]:
    """Get exercises filtered by difficulty level."""
    client = get_database_client()
    return client.get_exercises_by_difficulty(difficulty)

def save_workout_plan(user_goal: str, plan: str, safety_notes: str) -> bool:
    """Save a workout plan to the database."""
    client = get_database_client()
    return client.save_workout_plan(user_goal, plan, safety_notes)

def save_progress_evaluation(progress_data: str, evaluation: str, recommendations: str) -> bool:
    """Save a progress evaluation to the database."""
    client = get_database_client()
    return client.save_progress_evaluation(progress_data, evaluation, recommendations)
