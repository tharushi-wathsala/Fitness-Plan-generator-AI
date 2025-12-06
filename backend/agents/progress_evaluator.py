"""
Enhanced Progress Evaluator Agent - Evaluates user progress and provides adaptive feedback.
Maintains simple working structure while adding useful features.
"""

from tools.llm_client import ask_llama
import re
import math

class ProgressEvaluatorAgent:
    def __init__(self):
        """Initialize the Progress Evaluator Agent."""
        self.evaluation_count = 0
    
    def evaluate_progress(self, progress_data, original_goal=None, weeks_completed=None):
        """
        Evaluate user's progress based on their input data.
        Enhanced version that maintains simple output but adds smart features.
        
        Args:
            progress_data (str): The user's progress input
            original_goal (str, optional): Original goal for context
            weeks_completed (int, optional): Weeks completed for better analysis
            
        Returns:
            str: Progress evaluation analysis (same simple format as before)
        """
        # Build smarter prompt with context if available
        context_info = ""
        if original_goal:
            context_info += f"\nOriginal Goal Context: {original_goal}"
        if weeks_completed is not None:
            context_info += f"\nWeeks Completed: {weeks_completed}"
        
        # Quick metrics extraction for better analysis
        quick_metrics = self._extract_quick_metrics(progress_data)
        if quick_metrics:
            context_info += f"\nDetected Progress: {quick_metrics}"
        
        prompt = f"""
        You are a fitness progress evaluation expert. Analyze the user's progress data and provide a comprehensive evaluation.

        User's Progress Data: "{progress_data}"{context_info}

        Please evaluate:
        1. What progress has been made (strength, endurance, consistency, etc.)
        2. Areas of improvement
        3. Challenges or obstacles identified
        4. Adherence to the original plan
        5. Physical and mental changes reported
        6. Overall progress assessment (excellent, good, fair, needs improvement)

        Provide a detailed, encouraging evaluation that acknowledges both successes and areas for improvement.

        Format your response in clear paragraphs with bullet points for key findings.
        """
        
        try:
            self.evaluation_count += 1
            return ask_llama(
                prompt=prompt,
                max_tokens=1000,
                temperature=0.7
            )
            
        except Exception as e:
            return f"Error evaluating progress: {str(e)}"
    
    def generate_recommendations(self, progress_data, previous_plan=None):
        """
        Generate adaptive recommendations based on progress evaluation.
        Enhanced with better context awareness.
        
        Args:
            progress_data (str): The user's progress input
            previous_plan (str, optional): The original workout plan for context
            
        Returns:
            str: Adaptive recommendations (same simple format)
        """
        # Add context if previous plan is available
        plan_context = ""
        if previous_plan:
            plan_context = "\nNote: Base recommendations on adapting the existing workout plan, not creating a completely new one."
        
        prompt = f"""
        You are a fitness adaptation specialist. Based on the user's progress data, provide specific recommendations for adjusting their fitness plan.

        User's Progress Data: "{progress_data}"{plan_context}

        Please provide practical recommendations in these categories:

        🏋️ WORKOUT ADJUSTMENTS:
        - Specific changes to intensity, volume, or frequency
        - Exercise modifications if needed
        - Progressive overload strategies

        💪 RECOVERY & REST:
        - Rest day recommendations
        - Recovery techniques
        - Sleep and stress management

        🥗 NUTRITION & LIFESTYLE:
        - Dietary suggestions aligned with goals
        - Hydration and timing tips
        - Lifestyle adjustments

        🎯 GOAL MANAGEMENT:
        - Goal adjustments if appropriate
        - Timeline for changes
        - Motivation strategies

        Make your recommendations specific, actionable, and tailored to the user's current situation.
        Focus on small, implementable changes rather than complete overhauls.
        """
        
        try:
            return ask_llama(
                prompt=prompt,
                max_tokens=1000,
                temperature=0.7
            )
            
        except Exception as e:
            return f"Error generating recommendations: {str(e)}"
    
    def _extract_quick_metrics(self, progress_data):
        """
        Simple metric extraction to help the LLM understand progress better.
        Returns a string summary of detected metrics.
        """
        text_lower = progress_data.lower()
        metrics = []
        
        # Weight changes
        weight_match = re.search(r'(lost|gained|down|up)\s*(\d+)\s*(pounds?|lbs?|kgs?)', text_lower)
        if weight_match:
            direction = "lost" if weight_match.group(1) in ['lost', 'down'] else "gained"
            metrics.append(f"{direction} {weight_match.group(2)} {weight_match.group(3)}")
        
        # Performance improvements
        if any(word in text_lower for word in ['pushups', 'squats', 'reps', 'weight']):
            perf_terms = []
            if 'pushups' in text_lower:
                perf_terms.append('pushups')
            if 'squats' in text_lower:
                perf_terms.append('squats')
            if 'reps' in text_lower:
                perf_terms.append('repetitions')
            if perf_terms:
                metrics.append(f"improved {', '.join(perf_terms)}")
        
        # Consistency indicators
        if any(word in text_lower for word in ['consistent', 'every day', '3 times', '4 times']):
            metrics.append("good consistency")
        elif any(word in text_lower for word in ['missed', 'skipped', 'struggled']):
            metrics.append("consistency challenges")
        
        # Recovery indicators
        if any(word in text_lower for word in ['tired', 'sore', 'fatigued']):
            metrics.append("recovery needed")
        elif any(word in text_lower for word in ['energized', 'strong', 'recovered']):
            metrics.append("good recovery")
        
        return ", ".join(metrics) if metrics else None
    
    def quick_assessment(self, progress_data):
        """
        NEW FEATURE: Quick progress assessment without full LLM call.
        Returns a simple string assessment.
        """
        metrics = self._extract_quick_metrics(progress_data)
        text_lower = progress_data.lower()
        
        if not metrics:
            return "Progress update received. Use detailed evaluation for comprehensive analysis."
        
        # Simple rule-based assessment
        positive_indicators = ['lost', 'improved', 'consistent', 'energized', 'strong']
        negative_indicators = ['gained', 'struggled', 'tired', 'sore', 'missed']
        
        positive_count = sum(1 for indicator in positive_indicators if indicator in text_lower)
        negative_count = sum(1 for indicator in negative_indicators if indicator in text_lower)
        
        if positive_count > negative_count:
            sentiment = "Positive progress detected! 🎯"
        elif negative_count > positive_count:
            sentiment = "Some challenges noted. 💪"
        else:
            sentiment = "Mixed progress. 📊"
        
        return f"Quick Assessment: {sentiment} Detected: {metrics}"
    
    def get_evaluation_stats(self):
        """
        NEW FEATURE: Simple statistics about evaluations performed.
        """
        return f"Total evaluations performed: {self.evaluation_count}"
    
    def display_workout_plan_message(self, workout_plan, user_input):
        """
        Display a formatted message showing the workout plan and user input.
        
        Args:
            workout_plan (dict): The workout plan data
            user_input (str): User's input/feedback about the plan
            
        Returns:
            str: Formatted message for display
        """
        try:
            # Extract key information from workout plan
            plan_data = workout_plan.get('plan_data', {})
            metadata = plan_data.get('metadata', {})
            summary = plan_data.get('summary', {})
            
            # Build the display message
            message_parts = []
            
            # Header
            message_parts.append("🏋️ **YOUR WORKOUT PLAN** 🏋️")
            message_parts.append("=" * 50)
            
            # Plan overview
            if metadata.get('goal'):
                message_parts.append(f"🎯 **Goal:** {metadata['goal']}")
            
            if summary.get('focus'):
                message_parts.append(f"💪 **Focus:** {summary['focus']}")
            
            if summary.get('frequency'):
                message_parts.append(f"📅 **Frequency:** {summary['frequency']}")
            
            if summary.get('duration'):
                message_parts.append(f"⏱️ **Duration:** {summary['duration']}")
            
            message_parts.append("")
            
            # User input section
            message_parts.append("📝 **YOUR FEEDBACK:**")
            message_parts.append("-" * 30)
            message_parts.append(f'"{user_input}"')
            message_parts.append("")
            
            # Plan details
            if plan_data.get('plan_text'):
                message_parts.append("📋 **PLAN DETAILS:**")
                message_parts.append("-" * 30)
                # Truncate plan text if too long
                plan_text = plan_data['plan_text']
                if len(plan_text) > 500:
                    plan_text = plan_text[:500] + "...\n[Plan continues - see full details in your dashboard]"
                message_parts.append(plan_text)
            
            # Safety notes
            safety_notes = plan_data.get('safety_notes', [])
            if safety_notes:
                message_parts.append("")
                message_parts.append("⚠️ **SAFETY REMINDERS:**")
                message_parts.append("-" * 30)
                for note in safety_notes[:3]:  # Show first 3 safety notes
                    message_parts.append(f"• {note}")
            
            # Footer
            message_parts.append("")
            message_parts.append("=" * 50)
            message_parts.append("💡 **Next Steps:** Follow your plan consistently and track your progress!")
            
            return "\n".join(message_parts)
            
        except Exception as e:
            return f"Error displaying workout plan: {str(e)}"
    
    def generate_personalized_message(self, workout_plan, user_input):
        """
        Generate a personalized message based on workout plan and user input.
        
        Args:
            workout_plan (dict): The workout plan data
            user_input (str): User's input/feedback about the plan
            
        Returns:
            str: Personalized message for the user
        """
        try:
            # Extract plan information
            plan_data = workout_plan.get('plan_data', {})
            metadata = plan_data.get('metadata', {})
            goal = metadata.get('goal', 'your fitness goals')
            
            # Create a personalized prompt
            prompt = f"""
            You are a supportive fitness coach. A user has received a workout plan and provided feedback.
            
            WORKOUT PLAN GOAL: {goal}
            USER'S FEEDBACK: "{user_input}"
            
            Generate a warm, encouraging, and personalized message that:
            1. Acknowledges their feedback
            2. Shows enthusiasm for their fitness journey
            3. Provides motivation and encouragement
            4. Gives 1-2 specific tips for success
            5. Keeps it concise (under 200 words)
            
            Make it feel personal and supportive, like a real coach would speak to their client.
            """
            
            try:
                personalized_message = ask_llama(
                    prompt=prompt,
                    max_tokens=300,
                    temperature=0.8
                )
                return personalized_message
            except Exception as e:
                # Fallback message if LLM fails
                return f"""
                Great to hear your thoughts on your workout plan! 🎉
                
                I can see you're committed to achieving your goal: {goal}
                
                Remember, consistency is key to success. Start with the plan as designed, and don't hesitate to adjust based on how your body responds. Every workout brings you closer to your goals!
                
                Keep up the great work! 💪
                """
                
        except Exception as e:
            return f"Error generating personalized message: {str(e)}"

    def update_progress(self, progress_data, original_goal=None, weeks_completed=None, previous_plan=None, saver=None):
        """
        Evaluate progress, generate recommendations, and persist the update.

        Args:
            progress_data (str): User-entered progress update text
            original_goal (str, optional): Goal context
            weeks_completed (int, optional): Weeks completed for context
            previous_plan (dict|str, optional): Prior plan context for recs
            saver (callable, optional): Function(progress_data, evaluation, recommendations) -> bool

        Returns:
            dict: { success, evaluation, recommendations, quick_assessment }
        """
        try:
            evaluation = self.evaluate_progress(progress_data, original_goal=original_goal, weeks_completed=weeks_completed)
            recommendations = self.generate_recommendations(progress_data, previous_plan=previous_plan)
            quick = self.quick_assessment(progress_data)

            saved = None
            if callable(saver):
                try:
                    saved = saver(progress_data, evaluation, recommendations)
                except Exception as save_err:
                    saved = False
                    print(f"Save progress error: {save_err}")

            return {
                'success': True,
                'evaluation': evaluation,
                'recommendations': recommendations,
                'quick_assessment': quick,
                'saved': saved
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to update progress: {str(e)}"
            }

    def adjust_plan_intensity(self, plan_result, difficulty_feedback):
        """
        Adjust plan intensity based on user feedback ('hard' or 'easy').

        Args:
            plan_result (dict): Plan result as returned by ExercisePlannerAgent.create_plan
            difficulty_feedback (str): 'hard' to reduce intensity, 'easy' to increase

        Returns:
            dict: Updated plan_result with modified intensity
        """
        if not isinstance(plan_result, dict) or not plan_result.get('plan_data'):
            return {
                'success': False,
                'error': 'Invalid plan_result format'
            }

        feedback = (difficulty_feedback or '').strip().lower()
        if feedback not in ['hard', 'too hard', 'easy', 'too easy']:
            return {
                'success': False,
                'error': "difficulty_feedback must be 'hard' or 'easy'"
            }

        plan_data = dict(plan_result.get('plan_data', {}))
        updated = dict(plan_result)

        # Determine adjustment factor
        if feedback in ['hard', 'too hard']:
            factor = 0.85  # reduce volume/intensity by 15%
            freq_delta = -1
            direction = 'reduced'
        else:
            factor = 1.15  # increase by 15%
            freq_delta = 1
            direction = 'increased'

        # Adjust plan_text numbers: sets, reps, kg, minutes, seconds
        plan_text = plan_data.get('plan_text', '')
        plan_text_adjusted = self._adjust_numeric_training_text(plan_text, factor)

        # Adjust structured exercises sets_reps
        structured = dict(plan_data.get('structured_plan', {}) or {})
        exercises = structured.get('exercises', []) or []
        adjusted_exercises = []
        for ex in exercises:
            ex_copy = dict(ex)
            ex_copy['sets_reps'] = self._adjust_sets_reps_string(ex.get('sets_reps', ''), factor)
            adjusted_exercises.append(ex_copy)
        if exercises:
            structured['exercises'] = adjusted_exercises

        # Adjust frequency in metadata and summary if present
        metadata = dict(plan_data.get('metadata', {}) or {})
        weekly_freq = metadata.get('weekly_frequency')
        if isinstance(weekly_freq, int):
            new_freq = max(2, min(6, weekly_freq + freq_delta))
            metadata['weekly_frequency'] = new_freq

        summary = dict(plan_data.get('summary', {}) or {})
        if summary.get('frequency'):
            # Expect format like "3 days/week"
            try:
                parts = summary['frequency'].split()[0]
                current = int(parts)
                new_freq_disp = max(2, min(6, current + freq_delta))
                summary['frequency'] = f"{new_freq_disp} days/week"
            except Exception:
                pass

        # Write back adjusted plan_data
        plan_data['plan_text'] = plan_text_adjusted
        if structured:
            plan_data['structured_plan'] = structured
        if summary:
            plan_data['summary'] = summary
        if metadata:
            plan_data['metadata'] = metadata

        updated['plan_data'] = plan_data
        updated['adjustment'] = {
            'applied': True,
            'based_on_feedback': feedback,
            'intensity_change': direction,
            'factor': factor
        }

        return {
            'success': True,
            'plan_data': plan_data,
            'adjustment': updated['adjustment']
        }

    def _adjust_numeric_training_text(self, text, factor):
        """Adjusts numeric training cues in free text by the given factor."""
        if not text or not isinstance(text, str):
            return text

        def clamp_int(val, min_v, max_v):
            try:
                return max(min_v, min(max_v, int(val)))
            except Exception:
                return val

        # Adjust patterns like "3 sets of 8-10 reps"
        def replace_sets_reps(match):
            sets = clamp_int(round(int(match.group(1)) * factor), 1, 10)
            left = clamp_int(round(int(match.group(2)) * factor), 1, 50)
            right = clamp_int(round(int(match.group(3)) * factor), 1, 60)
            if left == right:
                return f"{sets} sets of {left} reps"
            low, high = (left, right) if left < right else (right, left)
            return f"{sets} sets of {low}-{high} reps"

        text = re.sub(r"(\d+)\s*sets?\s*of\s*(\d+)\s*[-–to]+\s*(\d+)\s*reps?", replace_sets_reps, text, flags=re.IGNORECASE)

        # Adjust patterns like "3 sets of 10 reps"
        def replace_sets_reps_simple(match):
            sets = clamp_int(round(int(match.group(1)) * factor), 1, 10)
            reps = clamp_int(round(int(match.group(2)) * factor), 1, 50)
            return f"{sets} sets of {reps} reps"

        text = re.sub(r"(\d+)\s*sets?\s*of\s*(\d+)\s*reps?", replace_sets_reps_simple, text, flags=re.IGNORECASE)

        # Adjust compact patterns like "3x10" or "4 x 12"
        def replace_compact(match):
            sets = clamp_int(round(int(match.group(1)) * factor), 1, 10)
            reps = clamp_int(round(int(match.group(2)) * factor), 1, 50)
            return f"{sets} x {reps}"

        text = re.sub(r"(\d+)\s*[x×]\s*(\d+)", replace_compact, text)

        # Adjust kg/lb numbers: "60kg", "135 lbs"
        def replace_weight(match):
            num = clamp_int(round(int(match.group(1)) * factor), 1, 1000)
            unit = match.group(2)
            return f"{num}{unit}"

        text = re.sub(r"(\d+)\s*(kg|kgs|lb|lbs)", replace_weight, text, flags=re.IGNORECASE)

        # Adjust time like minutes/seconds: "60 seconds", "2-3 min"
        def replace_time_range(match):
            a = clamp_int(round(int(match.group(1)) * factor), 10, 600)
            b = clamp_int(round(int(match.group(2)) * factor), 10, 900)
            low, high = (a, b) if a < b else (b, a)
            unit = match.group(3)
            return f"{low}-{high} {unit}"

        text = re.sub(r"(\d+)\s*[-–to]+\s*(\d+)\s*(seconds?|secs?|minutes?|mins?)", replace_time_range, text, flags=re.IGNORECASE)

        def replace_time_simple(match):
            num = clamp_int(round(int(match.group(1)) * factor), 10, 900)
            unit = match.group(2)
            return f"{num} {unit}"

        text = re.sub(r"(\d+)\s*(seconds?|secs?|minutes?|mins?)", replace_time_simple, text, flags=re.IGNORECASE)

        return text

    def _adjust_sets_reps_string(self, s, factor):
        """Adjusts a sets/reps string by factor."""
        if not s:
            return s
        # Reuse numeric adjustment but ensure typical sets/reps forms remain concise
        adjusted = self._adjust_numeric_training_text(s, factor)
        # Normalize common separators
        adjusted = adjusted.replace('×', 'x')
        adjusted = re.sub(r"\s*x\s*", ' x ', adjusted)
        return adjusted

# Usage examples - maintains EXACT same interface as your working version
if __name__ == "__main__":
    evaluator = ProgressEvaluatorAgent()
    
    # OLD WAY (still works exactly the same)
    progress_text = "I've lost 5 pounds and can do 15 pushups now!"
    evaluation = evaluator.evaluate_progress(progress_text)
    recommendations = evaluator.generate_recommendations(progress_text)
    
    print("EVALUATION:")
    print(evaluation)
    print("\nRECOMMENDATIONS:")
    print(recommendations)
    
    # NEW FEATURES (optional)
    quick_assess = evaluator.quick_assessment(progress_text)
    stats = evaluator.get_evaluation_stats()
    
    print(f"\nQUICK ASSESSMENT: {quick_assess}")
    print(f"STATS: {stats}")
