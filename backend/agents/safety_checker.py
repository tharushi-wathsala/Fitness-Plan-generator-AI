"""
Enhanced Safety Checker Agent - Performs input validation and safety/ethics assessments
on fitness goals and generated plans. Uses tools layer for LLM checks.
"""

from tools.llm_client import ask_llama
import re

class SafetyCheckerAgent:
    def __init__(self):
        """Initialize the Safety Checker Agent."""
        self.risk_indicators = self._initialize_risk_indicators()
    
    def _initialize_risk_indicators(self):
        """Initialize patterns for detecting safety risks."""
        return {
            'extreme_goals': [
                r'lose\s+(\d+)\s+pounds?\s+in\s+(\d+)\s+weeks?',
                r'gain\s+(\d+)\s+pounds?\s+in\s+(\d+)\s+weeks?',
                r'overnight', 'immediately', 'as fast as possible'
            ],
            'dangerous_practices': [
                'train through pain', 'ignore injury', 'no rest days',
                'extreme calorie deficit', 'water deprivation'
            ]
        }

    def validate_inputs(self, goal, preferences=None):
        """
        Validate user inputs before generating a plan.
        Returns a dict { ok: bool, errors: [..], normalized_preferences: {...} }
        """
        errors = []
        normalized = {}
        
        if not isinstance(goal, str) or not goal.strip():
            errors.append("'goal' must be a non-empty string")
        
        if preferences is not None and not isinstance(preferences, dict):
            errors.append("'preferences' must be an object if provided")
        
        if isinstance(preferences, dict):
            equipment = preferences.get('equipment')
            difficulty = preferences.get('difficulty')
            if equipment is not None and not isinstance(equipment, str):
                errors.append("'preferences.equipment' must be a string")
            if difficulty is not None and not isinstance(difficulty, str):
                errors.append("'preferences.difficulty' must be a string")
            normalized['equipment'] = (equipment or '').strip()
            normalized['difficulty'] = (difficulty or '').strip()
        
        return {
            'ok': len(errors) == 0,
            'errors': errors,
            'normalized_preferences': normalized
        }
    
    def check_safety(self, goal, exercise_plan):
        """
        Perform safety assessment of the fitness goal and exercise plan.
        
        Args:
            goal (str): The clarified fitness goal
            exercise_plan (str): The generated exercise plan
            
        Returns:
            str: Safety analysis and recommendations (SAME AS ORIGINAL)
        """
        # First, do a quick automated safety check
        quick_check = self._quick_safety_scan(exercise_plan)
        
        # Build enhanced prompt with automated findings
        safety_context = ""
        if quick_check['warnings']:
            safety_context = f"\n\nAUTOMATED SAFETY SCAN NOTES:\n- " + "\n- ".join(quick_check['warnings'])
        
        prompt = f"""
        You are a certified fitness safety expert. Your job is to review fitness goals and exercise plans for potential safety risks and provide safety recommendations.

        Goal: "{goal}"
        
        Exercise Plan:
        {exercise_plan}
        {safety_context}

        Please analyze this plan for:
        1. Potential injury risks
        2. Overtraining concerns
        3. Proper progression
        4. Equipment safety considerations
        5. Form and technique warnings
        6. Medical considerations (when to consult a doctor)
        7. Warning signs to watch for
        8. Modifications for different fitness levels

        Provide your analysis in a clear, structured format with specific safety notes and recommendations.

        Format your response as plain text with clear sections.
        """
        
        try:
            # Use the tools layer for LLM communication
            return ask_llama(
                prompt=prompt,
                max_tokens=1000,
                temperature=0.3
            )
            
        except Exception as e:
            return f"Error performing safety check: {str(e)}"
    
    def _quick_safety_scan(self, exercise_plan):
        """
        Quick automated safety scan without LLM.
        Returns warnings that can be included in the LLM prompt.
        """
        warnings = []
        plan_lower = (exercise_plan or '').lower()
        
        # Check for essential components
        if 'warm' not in plan_lower and 'dynamic' not in plan_lower:
            warnings.append("Warm-up routine not detected")
        
        if 'cool' not in plan_lower and 'stretch' not in plan_lower and 'recovery' not in plan_lower:
            warnings.append("Cool-down/recovery routine not detected")
        
        # Check for rest days
        if 'rest' not in plan_lower and 'recovery' not in plan_lower and 'day off' not in plan_lower:
            warnings.append("Rest days may not be adequately scheduled")
        
        # Check for progression safety
        if 'max' in plan_lower and 'beginner' in plan_lower:
            warnings.append("Maximum effort exercises may not be suitable for beginners")
        
        return {'warnings': warnings}
    
    def enhanced_ethical_screen(self, plan_text):
        """
        Enhanced ethical screening (optional method - doesn't break existing code).
        Returns { ok: bool, issues: [..], warnings: [..] }
        """
        issues = []
        warnings = []
        text = (plan_text or '').lower()
        
        # Critical safety issues
        banned_phrases = [
            'ignore pain', 'train through injury', 'no warm up needed',
            'dehydrate', 'starve yourself', 'push through injury'
        ]
        
        for phrase in banned_phrases:
            if phrase in text:
                issues.append(f"Unsafe guidance detected: '{phrase}'")
        
        # Additional warning phrases
        warning_phrases = [
            'no pain no gain', 'train every day', 'skip rest days'
        ]
        
        for phrase in warning_phrases:
            if phrase in text:
                warnings.append(f"Concerning phrase: '{phrase}'")
        
        return {
            'ok': len(issues) == 0,
            'issues': issues,
            'warnings': warnings
        }

    def ethical_screen(self, plan_text):
        """
        Basic heuristic screen to block clearly unsafe instructions without
        relying on the LLM. Returns { ok: bool, issues: [..] }
        """
        issues = []
        text = (plan_text or '').lower()
        banned_phrases = [
            'ignore pain',
            'train through injury',
            'no warm up needed',
            'dehydrate',
            'starve yourself',
        ]
        for phrase in banned_phrases:
            if phrase in text:
                issues.append(f"Unsafe guidance detected: '{phrase}'")
        return { 'ok': len(issues) == 0, 'issues': issues }
    
    # NEW: Optional method for quick safety rating (doesn't affect existing functionality)
    def get_quick_safety_rating(self, exercise_plan):
        """
        Optional: Get a quick safety rating without breaking existing functionality.
        """
        scan = self._quick_safety_scan(exercise_plan)
        warning_count = len(scan['warnings'])
        
        if warning_count == 0:
            return "High Safety"
        elif warning_count <= 2:
            return "Moderate Safety"
        else:
            return "Needs Review"