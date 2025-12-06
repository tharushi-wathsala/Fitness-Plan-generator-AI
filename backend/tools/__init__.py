# Tools package for external service integrations
from .llm_client import ask_llama
from .database import (
    get_exercises_by_equipment,
    get_exercises_by_category,
    get_exercises_by_difficulty,
    get_all_exercises,
    save_workout_plan,
    save_progress_evaluation,
    get_database_client
)

__all__ = [
    'ask_llama',
    'get_exercises_by_equipment',
    'get_exercises_by_category', 
    'get_exercises_by_difficulty',
    'get_all_exercises',
    'save_workout_plan',
    'save_progress_evaluation',
    'get_database_client'
]
