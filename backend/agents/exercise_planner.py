from datetime import datetime
import re
from tools.llm_client import ask_llama
from tools.database import (
    get_all_exercises,
    get_exercises_by_equipment,
    get_exercises_by_difficulty,
)

class ExercisePlannerAgent:
    def __init__(self):
        """Initialize the Exercise Planner Agent."""
        pass
    
    def analyze_goal_intent(self, clarified_goal):
        """
        Use NLP to understand HOW to structure the plan, not which exercises to filter.
        """
        goal_lower = clarified_goal.lower()
        
        analysis = {
            'workout_focus': self._determine_workout_focus(goal_lower),
            'recommended_frequency': self._suggest_frequency(goal_lower),
            'progression_style': self._suggest_progression(goal_lower),
            'priority_elements': self._identify_priorities(goal_lower),
            'duration_weeks': self._extract_duration(goal_lower)  # Extract duration from goal
        }
        
        return analysis
    
    def _extract_duration(self, goal_text):
        """
        Enhanced duration extraction with more patterns.
        """
        # Enhanced week patterns
        week_patterns = [
            r'(\d+)\s*week',
            r'(\d+)\s*wk',
            r'for\s*(\d+)\s*weeks',
            r'over\s*(\d+)\s*weeks',
            r'(\d+)\s*month',  # Convert months to weeks (1 month = 4 weeks)
            r'(\d+)\s*day\s*plan',
            r'(\d+)\s*day\s*program',
            r'(\d+)\s*day\s*routine',
            r'(\d+)\s*sessions?',
            r'(\d+)\s*workouts?',
            r'(\d+)[-]?week',
            r'quarter\s*(\d+)',  # "next quarter", "in 2 quarters"
        ]
        
        for pattern in week_patterns:
            match = re.search(pattern, goal_text, re.IGNORECASE)
            if match:
                weeks = int(match.group(1))
                # If pattern contains "month", convert to weeks
                if 'month' in pattern:
                    weeks = weeks * 4
                return max(1, min(weeks, 16))  # Extended to 16 weeks max
        
        # Enhanced day patterns and convert to weeks
        day_patterns = [
            r'(\d+)\s*day',
            r'(\d+)\s*days',
            r'for\s*(\d+)\s*days',
            r'(\d+)\s*day\s*challenge',
            r'(\d+)\s*day\s*program'
        ]
        
        for pattern in day_patterns:
            match = re.search(pattern, goal_text, re.IGNORECASE)
            if match:
                days = int(match.group(1))
                weeks = max(1, days // 7)  # Convert days to weeks (minimum 1 week)
                return min(weeks, 16)  # Extended to 16 weeks max
        
        # Default duration if no specific duration mentioned
        return 4
    
    def _determine_workout_focus(self, goal_text):
        """More detailed workout focus analysis"""
        goal_lower = goal_text.lower()
        
        focus_keywords = {
            'strength': ['strength', 'strong', 'power', 'heavy', 'lift more', '1rm', 'one rep max', 'powerlifting'],
            'hypertrophy': ['muscle', 'size', 'mass', 'bulk', 'hypertrophy', 'grow', 'bigger', 'bodybuilding'],
            'endurance': ['endurance', 'stamina', 'cardio', 'aerobic', 'marathon', 'running', 'cycling', 'swimming'],
            'fat_loss': ['weight loss', 'fat loss', 'burn fat', 'slim', 'lean', 'cutting', 'weight reduction'],
            'toning': ['tone', 'define', 'sculpt', 'shape', 'firm', 'toned', 'definition'],
            'mobility': ['mobility', 'flexibility', 'range of motion', 'stiff', 'tight', 'yoga', 'pilates'],
            'rehabilitation': ['rehab', 'recover', 'injury', 'pain', 'physical therapy', 'recovery'],
            'sports': ['sports', 'athletic', 'performance', 'game', 'competition', 'sport-specific'],
            'general_fitness': ['general', 'overall', 'wellness', 'health', 'fitness', 'get in shape']
        }
        
        # Count keyword matches for each focus
        focus_scores = {}
        for focus, keywords in focus_keywords.items():
            score = sum(1 for keyword in keywords if keyword in goal_lower)
            if score > 0:
                focus_scores[focus] = score
        
        if focus_scores:
            return max(focus_scores.items(), key=lambda x: x[1])[0]
        
        return 'general_fitness'
    
    def _suggest_frequency(self, goal_text):
        """More nuanced frequency recommendations"""
        goal_lower = goal_text.lower()
        
        # Analyze time availability hints
        time_indicators = {
            'busy': ['busy', 'limited time', 'hectic', 'full schedule', 'work', 'job', 'family', 'kids'],
            'available': ['free time', 'flexible', 'available', 'can train', 'time to train', 'flexible schedule'],
            'dedicated': ['dedicated', 'serious', 'committed', 'focus', 'priority', 'all in']
        }
        
        time_score = 0
        for indicator_type, keywords in time_indicators.items():
            if any(keyword in goal_lower for keyword in keywords):
                if indicator_type == 'busy':
                    time_score -= 1
                elif indicator_type == 'available':
                    time_score += 1
                elif indicator_type == 'dedicated':
                    time_score += 2
        
        # Base frequency on goal intensity and time availability
        if any(word in goal_lower for word in ['intense', 'aggressive', 'quick', 'fast', 'maximum', 'hardcore']):
            base_freq = 4 + time_score
        elif any(word in goal_lower for word in ['moderate', 'balanced', 'steady', 'consistent', 'maintain']):
            base_freq = 3 + time_score
        elif any(word in goal_lower for word in ['light', 'gentle', 'beginner', 'easy', 'start', 'introductory']):
            base_freq = 2 + time_score
        else:
            base_freq = 3 + time_score
        
        return max(2, min(base_freq, 6))  # Keep between 2-6 days
    
    def _suggest_progression(self, goal_text):
        if any(word in goal_text for word in ['linear', 'consistent', 'steady', 'progressive']):
            return 'linear'
        elif any(word in goal_text for word in ['varied', 'mix', 'different', 'diverse', 'change']):
            return 'varied'
        elif any(word in goal_text for word in ['periodized', 'cycled', 'phased']):
            return 'periodized'
        else:
            return 'linear'
    
    def _identify_priorities(self, goal_text):
        priorities = []
        if any(word in goal_text for word in ['form', 'technique', 'proper', 'correct form']):
            priorities.append('technique')
        if any(word in goal_text for word in ['progressive', 'increase', 'improve', 'progress', 'advance']):
            priorities.append('progression')
        if any(word in goal_text for word in ['consistent', 'routine', 'habit', 'regular', 'discipline']):
            priorities.append('consistency')
        if any(word in goal_text for word in ['safety', 'safe', 'injury prevention', 'prevent injury']):
            priorities.append('safety')
        if any(word in goal_text for word in ['enjoyment', 'fun', 'enjoy', 'motivation']):
            priorities.append('enjoyment')
        return priorities if priorities else ['balanced_approach']

    def create_plan(self, clarified_goal, preferences=None):
        """
        Create a detailed exercise plan with structured data for UI.
        """
        preferences = preferences or {}
        try:
            # Normalize equipment and difficulty preferences
            equipment_pref = preferences.get('equipment')
            difficulty_pref = (preferences.get('difficulty') or '').strip().lower()

            exercises = []

            # Handle equipment filtering
            if equipment_pref:
                # ✅ Support multiple equipment selections (list or comma-separated string)
                if isinstance(equipment_pref, str):
                    requested_equipment = [e.strip().lower() for e in equipment_pref.split(',') if e.strip()]
                elif isinstance(equipment_pref, list):
                    requested_equipment = [str(e).strip().lower() for e in equipment_pref if str(e).strip()]
                else:
                    requested_equipment = []

                # Combine exercises from all selected equipment
                if requested_equipment:
                    for eq in requested_equipment:
                        try:
                            eq_exercises = get_exercises_by_equipment(eq)
                            exercises.extend(eq_exercises)
                        except Exception as eq_err:
                            print(f"Warning: Could not load exercises for equipment '{eq}': {eq_err}")
                    
                    # Remove duplicates by exercise name
                    seen = set()
                    exercises = [ex for ex in exercises if not (ex['name'].lower() in seen or seen.add(ex['name'].lower()))]
                else:
                    exercises = get_all_exercises()
            else:
                exercises = get_all_exercises()

            # Handle difficulty filtering - FIXED: Use get_exercises_by_difficulty
            if difficulty_pref:
                try:
                    # First try to get exercises by difficulty
                    difficulty_exercises = get_exercises_by_difficulty(difficulty_pref)
                    
                    # If we have equipment-filtered exercises, intersect with difficulty
                    if exercises:
                        # Create a set of exercise names from difficulty exercises for fast lookup
                        difficulty_exercise_names = {ex['name'].lower() for ex in difficulty_exercises}
                        # Filter existing exercises to only include those that match the difficulty
                        exercises = [ex for ex in exercises if ex['name'].lower() in difficulty_exercise_names]
                    else:
                        # If no equipment filtering was done, use difficulty exercises directly
                        exercises = difficulty_exercises
                        
                except Exception as diff_err:
                    print(f"Warning: Could not load exercises by difficulty '{difficulty_pref}': {diff_err}")
                    # Fallback: filter existing exercises by difficulty field
                    exercises = [
                        ex for ex in exercises
                        if ex.get('difficulty', '').lower() == difficulty_pref
                    ]

        except Exception as e:
            return {
                'success': False,
                'error': f"Error retrieving exercises: {str(e)}",
                'plan_data': None
            }

        # Handle no exercises found
        if not exercises:
            hint = []
            if equipment_pref:
                hint.append(f"equipment={equipment_pref}")
            if difficulty_pref:
                hint.append(f"difficulty='{difficulty_pref}'")
            criteria = ", ".join(hint) if hint else "no filters"
            
            return {
                'success': False,
                'error': f"No exercises found for the specified criteria ({criteria}). Please adjust your preferences.",
                'plan_data': None
            }

        # Analyze the goal to understand HOW to structure the plan
        goal_analysis = self.analyze_goal_intent(clarified_goal)
        duration_weeks = goal_analysis['duration_weeks']
        
        # Format exercises for the LLM
        exercise_list = self._format_exercise_list(exercises)
        
        prompt = f"""
        You are a professional fitness trainer creating a detailed workout plan.

        USER'S GOAL: {clarified_goal}

        GOAL ANALYSIS:
        - Primary Focus: {goal_analysis['workout_focus'].replace('_', ' ').title()}
        - Recommended Frequency: {goal_analysis['recommended_frequency']} days per week
        - Duration: {duration_weeks} weeks
        - Progression Style: {goal_analysis['progression_style'].title()}
        - Priorities: {', '.join(goal_analysis['priority_elements']).replace('_', ' ').title()}

        AVAILABLE EXERCISES:
        {exercise_list}

        Create a comprehensive {goal_analysis['recommended_frequency']}-day-per-week, {duration_weeks}-week fitness plan.

        IMPORTANT: You must ONLY use exercises from the provided list above.

        Include:
        1. Weekly schedule for all {duration_weeks} weeks
        2. Exercises (sets/reps)
        3. Rest periods
        4. Warm-up & cool-down
        5. Progression plan
        6. Form & safety tips
        7. Recovery recommendations
        8. Nutrition guidelines aligned with the goal

        OUTPUT RULES (IMPORTANT):
1. Return ONLY valid HTML wrapped inside <html><body>...</body></html>.
2. NO text, markdown, JSON, comments, or explanations outside HTML.
3. Use card-style sections for each week/day with pink & purple mixed backgrounds (e.g., gradients or alternating shades).
4. Use inline CSS
   Styling must include:
   - Neutral backgrounds for general sections
   - Accent heading colors - #B19CD9 , #CBC3E3 , #D8BFD8 , #E6E6FA , #CCCCFF , #10B981 , #1E40AF , #3B82F6
   - Highlights
   - use tables
   - Padding, spacing, rounded corners, subtle shadows (keep compact and visually balanced)
5. Structure must be clean and professional:
   - Week → Day → Exercises
   - Warm-up, Main Exercises, Cool-down
   - Progression notes
   - Safety & Recovery
   - Nutrition
6. Final output must be visually appealing and easy to read on both desktop and mobile.
7. Include a summary user-friendly table at the bottom of the workout plan.
8. Final output = ONLY HTML, no other content outside <html><body>...</body></html>.


        The plan should be appropriate for a {duration_weeks}-week duration with proper progression throughout.
        Ensure the plan is sustainable and includes variety to maintain motivation.
        """

        try:
            plan_text = ask_llama(
                prompt=prompt,
                max_tokens=5000,  # Increased for more comprehensive plans
                temperature=0.7
            )

            structured_plan = self._parse_plan_structure(plan_text)

            return {
                'success': True,
                'plan_data': {
                    'plan_text': plan_text,
                    'structured_plan': structured_plan,
                    'metadata': {
                        'goal': clarified_goal,
                        'preferences': preferences,
                        'analysis': goal_analysis,
                        'exercise_count': len(exercises),
                        'generated_at': datetime.now().isoformat(),
                        'duration_weeks': duration_weeks,  # Use extracted duration
                        'weekly_frequency': goal_analysis['recommended_frequency']
                    },
                    'summary': self._generate_plan_summary(goal_analysis, exercises, duration_weeks),
                    'safety_notes': self._generate_safety_notes(goal_analysis, preferences)
                }
            }

        except Exception as e:
            return {
                'success': False,
                'error': f"Error creating exercise plan: {str(e)}",
                'plan_data': None
            }

    def _parse_plan_structure(self, plan_text):
        sections = {
            'overview': '',
            'weekly_schedule': '',
            'exercises': [],
            'progression': '',
            'tips': '',
            'recovery': '',
            'nutrition': ''
        }
        
        lines = plan_text.split('\n')
        current_section = 'overview'
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            line_lower = line.lower()
            if line_lower.startswith('week') or 'schedule' in line_lower or 'day' in line_lower:
                current_section = 'weekly_schedule'
            elif 'progression' in line_lower or 'week by week' in line_lower or 'progressive' in line_lower:
                current_section = 'progression'
            elif 'recovery' in line_lower or 'rest' in line_lower or 'sleep' in line_lower:
                current_section = 'recovery'
            elif 'nutrition' in line_lower or 'diet' in line_lower or 'food' in line_lower:
                current_section = 'nutrition'
            elif 'tip' in line_lower or 'note:' in line_lower or 'recommendation' in line_lower:
                current_section = 'tips'
            
            if self._is_exercise_line(line):
                exercise_info = self._parse_exercise_line(line)
                if exercise_info and exercise_info['name']:
                    sections['exercises'].append(exercise_info)
            
            if current_section in sections:
                sections[current_section] += line + '\n'
        
        return sections

    def _is_exercise_line(self, line):
        line_lower = line.lower()
        exercise_indicators = [
            'sets', 'reps', 'x', '×', 
            'bench', 'squat', 'deadlift', 'press', 'curl', 'row', 'pull', 'push',
            'lunges', 'crunches', 'plank', 'jump', 'run', 'cycle', 'lift', 'raise',
            'extension', 'curl', 'fly', 'pullup', 'chinup', 'dip', 'lunge', 'step'
        ]
        has_sets_reps = any(indicator in line_lower for indicator in ['sets', 'reps', 'x', '×'])
        has_exercise_name = any(indicator in line_lower for indicator in exercise_indicators)
        return has_sets_reps and has_exercise_name

    def _parse_exercise_line(self, line):
        """More robust exercise line parsing with multiple format support"""
        try:
            line_clean = line.strip('*-• \t').strip()
            
            # Try multiple parsing formats
            formats = [
                self._parse_colon_format,
                self._parse_dash_format, 
                self._parse_parentheses_format,
                self._parse_bullet_format
            ]
            
            for parser in formats:
                result = parser(line_clean)
                if result and result['name']:
                    return result
            
            # Fallback to basic parsing
            return self._parse_basic_format(line_clean)
            
        except Exception as e:
            print(f"Error parsing exercise line: {e}")
            return None

    def _parse_colon_format(self, line):
        """Parse 'Exercise Name: 3 sets of 10 reps' format"""
        if ':' in line:
            name_part, details_part = line.split(':', 1)
            return {
                'name': name_part.strip(),
                'sets_reps': details_part.strip(),
                'category': self._infer_exercise_category(name_part.strip())
            }
        return None

    def _parse_dash_format(self, line):
        """Parse 'Exercise Name - 3x10' format"""
        if ' - ' in line:
            name_part, details_part = line.split(' - ', 1)
            return {
                'name': name_part.strip(),
                'sets_reps': details_part.strip(),
                'category': self._infer_exercise_category(name_part.strip())
            }
        return None

    def _parse_parentheses_format(self, line):
        """Parse 'Exercise Name (3 sets, 10 reps)' format"""
        if '(' in line and ')' in line:
            start_idx = line.find('(')
            end_idx = line.find(')')
            name = line[:start_idx].strip()
            details = line[start_idx+1:end_idx].strip()
            return {
                'name': name,
                'sets_reps': details,
                'category': self._infer_exercise_category(name)
            }
        return None

    def _parse_bullet_format(self, line):
        """Parse bullet point formats"""
        if line.startswith(('•', '*', '-')) and any(char in line for char in ['x', '×', 'sets', 'reps']):
            # Remove bullet and parse
            clean_line = line.lstrip('•*- ').strip()
            return self._parse_basic_format(clean_line)
        return None

    def _parse_basic_format(self, line_clean):
        """Original basic parsing as fallback"""
        sets_reps_match = re.search(r'(\d+)\s*(?:x|×|sets? of)\s*(\d+)\s*reps?', line_clean, re.IGNORECASE)
        if sets_reps_match:
            sets = sets_reps_match.group(1)
            reps = sets_reps_match.group(2)
            sets_reps = f"{sets} sets of {reps} reps"
            name = re.sub(r'\d+\s*(?:x|×|sets? of)\s*\d+\s*reps?', '', line_clean, flags=re.IGNORECASE).strip()
        else:
            numbers = re.findall(r'\d+', line_clean)
            if len(numbers) >= 2:
                sets_reps = f"{numbers[0]} sets of {numbers[1]} reps"
                name = re.sub(r'\d+', '', line_clean, count=2).strip()
            else:
                sets_reps = "Check plan for details"
                name = line_clean
        
        name = re.sub(r'[*-•]\s*', '', name).strip()
        name = re.sub(r'^\d+\.?\s*', '', name).strip()
        if not name or len(name) < 2:
            return None
        return {
            'name': name,
            'sets_reps': sets_reps,
            'category': self._infer_exercise_category(name)
        }

    def _infer_exercise_category(self, exercise_name):
        upper_keywords = ['press', 'bench', 'shoulder', 'chest', 'back', 'pull', 'push', 'arm', 'bicep', 'tricep', 'curl', 'row', 'fly', 'raise', 'extension']
        lower_keywords = ['squat', 'deadlift', 'leg', 'lunge', 'calf', 'thigh', 'glute', 'hip', 'hamstring', 'quadricep', 'leg press', 'calf raise']
        core_keywords = ['crunch', 'plank', 'sit-up', 'core', 'ab', 'oblique', 'bridge', 'rotation', 'russian twist', 'leg raise']
        cardio_keywords = ['run', 'jog', 'cycle', 'bike', 'row', 'jump', 'burpee', 'sprint', 'walk', 'skip', 'jump rope']
        full_body_keywords = ['clean', 'snatch', 'thruster', 'kettlebell swing', 'burpee']
        
        name_lower = exercise_name.lower()
        
        if any(keyword in name_lower for keyword in full_body_keywords):
            return 'full_body'
        elif any(keyword in name_lower for keyword in upper_keywords):
            return 'upper_body'
        elif any(keyword in name_lower for keyword in lower_keywords):
            return 'lower_body'
        elif any(keyword in name_lower for keyword in core_keywords):
            return 'core'
        elif any(keyword in name_lower for keyword in cardio_keywords):
            return 'cardio'
        else:
            return 'general'
    
    def _generate_plan_summary(self, goal_analysis, exercises, duration_weeks):
        """More detailed and informative plan summary"""
        focus_map = {
            'strength': 'Strength Building',
            'hypertrophy': 'Muscle Growth & Hypertrophy', 
            'endurance': 'Endurance & Stamina Training',
            'fat_loss': 'Fat Loss & Body Composition',
            'toning': 'Muscle Toning & Definition',
            'mobility': 'Mobility & Flexibility',
            'rehabilitation': 'Rehabilitation & Recovery',
            'sports': 'Sports Performance',
            'general_fitness': 'General Fitness & Wellness'
        }
        
        # Enhanced category analysis
        categories = self._analyze_exercise_categories(exercises)
        
        # Calculate workout intensity
        intensity = self._estimate_workout_intensity(goal_analysis, categories)
        
        return {
            'focus': focus_map.get(goal_analysis['workout_focus'], 'General Fitness'),
            'frequency': f"{goal_analysis['recommended_frequency']} days per week",
            'duration': f"{duration_weeks} weeks",
            'total_exercises': len(exercises),
            'exercise_categories': categories,
            'progression_type': goal_analysis['progression_style'].title(),
            'priority': ', '.join([p.replace('_', ' ').title() for p in goal_analysis['priority_elements']]),
            'estimated_intensity': intensity,
            'workout_structure': self._suggest_workout_structure(goal_analysis),
            'key_focus_areas': self._identify_focus_areas(categories, goal_analysis)
        }

    def _analyze_exercise_categories(self, exercises):
        """More detailed exercise category analysis"""
        categories = {
            'upper_body': 0,
            'lower_body': 0, 
            'core': 0,
            'cardio': 0,
            'full_body': 0,
            'accessory': 0
        }
        
        for exercise in exercises:
            cat = exercise.get('category', 'general').lower()
            name_lower = exercise['name'].lower()
            
            # More precise categorization
            if any(word in name_lower for word in ['squat', 'deadlift', 'clean', 'snatch', 'thruster', 'kettlebell swing']):
                categories['full_body'] += 1
            elif any(word in cat for word in ['upper', 'chest', 'back', 'shoulder', 'arm']) or any(word in name_lower for word in ['press', 'row', 'curl', 'fly']):
                categories['upper_body'] += 1
            elif any(word in cat for word in ['lower', 'leg', 'glute', 'calf']) or any(word in name_lower for word in ['squat', 'lunge', 'leg press']):
                categories['lower_body'] += 1
            elif any(word in cat for word in ['core', 'ab']) or any(word in name_lower for word in ['crunch', 'plank', 'sit-up']):
                categories['core'] += 1
            elif any(word in cat for word in ['cardio']) or any(word in name_lower for word in ['run', 'jump', 'cycle']):
                categories['cardio'] += 1
            else:
                categories['accessory'] += 1
        
        return categories

    def _estimate_workout_intensity(self, goal_analysis, categories):
        """Estimate overall workout intensity"""
        focus = goal_analysis['workout_focus']
        frequency = goal_analysis['recommended_frequency']
        
        intensity_scores = {
            'strength': 8,
            'hypertrophy': 7, 
            'fat_loss': 6,
            'endurance': 5,
            'toning': 4,
            'general_fitness': 4,
            'mobility': 3,
            'rehabilitation': 2
        }
        
        base_intensity = intensity_scores.get(focus, 5)
        
        # Adjust based on frequency
        if frequency >= 5:
            base_intensity += 1
        elif frequency <= 2:
            base_intensity -= 1
        
        # Convert to descriptive level
        if base_intensity >= 8:
            return "High Intensity"
        elif base_intensity >= 6:
            return "Moderate-High Intensity" 
        elif base_intensity >= 4:
            return "Moderate Intensity"
        else:
            return "Low-Moderate Intensity"

    def _suggest_workout_structure(self, goal_analysis):
        """Suggest workout structure based on goal and frequency"""
        frequency = goal_analysis['recommended_frequency']
        focus = goal_analysis['workout_focus']
        
        structures = {
            2: {
                'strength': 'Full Body each session',
                'hypertrophy': 'Full Body with volume focus',
                'fat_loss': 'Full Body + Cardio',
                'general_fitness': 'Balanced Full Body'
            },
            3: {
                'strength': 'Push/Pull/Legs or Full Body',
                'hypertrophy': 'Upper/Lower/Full Body',
                'fat_loss': 'Full Body Circuit Training',
                'general_fitness': 'Full Body Variety'
            },
            4: {
                'strength': 'Upper/Lower split',
                'hypertrophy': 'Push/Pull/Legs/Upper',
                'fat_loss': 'Upper/Lower + Cardio',
                'general_fitness': 'Balanced Split'
            },
            5: {
                'strength': 'Body Part Split',
                'hypertrophy': 'Bro Split',
                'fat_loss': 'Metabolic Conditioning',
                'general_fitness': 'Varied Focus Split'
            }
        }
        
        return structures.get(frequency, {}).get(focus, 'Balanced Program')

    def _identify_focus_areas(self, categories, goal_analysis):
        """Identify key focus areas based on exercise distribution and goals"""
        focus_areas = []
        
        # Add focus areas based on goal
        focus = goal_analysis['workout_focus']
        if focus == 'strength':
            focus_areas.extend(['Compound Lifts', 'Progressive Overload', 'Strength Foundation'])
        elif focus == 'hypertrophy':
            focus_areas.extend(['Muscle Volume', 'Time Under Tension', 'Muscle Isolation'])
        elif focus == 'fat_loss':
            focus_areas.extend(['Metabolic Training', 'Calorie Burn', 'Circuit Training'])
        
        # Add focus areas based on exercise distribution
        if categories.get('upper_body', 0) > categories.get('lower_body', 0) + 3:
            focus_areas.append('Upper Body Emphasis')
        elif categories.get('lower_body', 0) > categories.get('upper_body', 0) + 3:
            focus_areas.append('Lower Body Emphasis')
        
        if categories.get('cardio', 0) >= 3:
            focus_areas.append('Cardiovascular Fitness')
        
        return focus_areas if focus_areas else ['Balanced Development']

    def _generate_safety_notes(self, goal_analysis, preferences):
        """More comprehensive and specific safety notes"""
        base_notes = [
            "Always consult with a healthcare professional before starting any new exercise program",
            "Listen to your body and rest when needed - pain is a warning sign",
            "Maintain proper form to prevent injuries, especially with heavy weights",
            "Stay hydrated and maintain proper nutrition to support your workouts",
            "Allow adequate warm-up (5-10 min) and cool-down (5 min) for each session",
            "If you feel dizzy, nauseous, or experience sharp pain, stop immediately"
        ]
        
        # Goal-specific safety notes
        goal_specific = self._get_goal_specific_safety(goal_analysis)
        
        # Difficulty-specific notes
        difficulty_specific = self._get_difficulty_safety(preferences)
        
        # Equipment-specific notes
        equipment_specific = self._get_equipment_safety(preferences)
        
        # Combine all notes and remove duplicates
        all_notes = base_notes + goal_specific + difficulty_specific + equipment_specific
        return list(dict.fromkeys(all_notes))  # Remove duplicates while preserving order

    def _get_goal_specific_safety(self, goal_analysis):
        """Get safety notes specific to workout focus"""
        focus = goal_analysis['workout_focus']
        safety_map = {
            'strength': [
                "Use spotters for heavy lifts like bench press and squats",
                "Focus on controlled movements rather than maximum weight initially",
                "Allow 48-72 hours recovery for the same muscle groups",
                "Progressively increase weight, not more than 5-10% per week",
                "Learn proper breathing techniques for heavy lifts"
            ],
            'hypertrophy': [
                "Focus on mind-muscle connection rather than just moving weight",
                "Ensure proper nutrition with adequate protein for muscle growth",
                "Don't sacrifice form for extra repetitions",
                "Include sufficient rest between sets (60-90 seconds)",
                "Avoid training the same muscle group on consecutive days"
            ],
            'fat_loss': [
                "Monitor intensity to avoid overtraining - use perceived exertion scale",
                "Combine with proper nutrition for best results",
                "Gradually increase duration and intensity week by week",
                "Include both cardio and strength training for optimal fat loss",
                "Stay in a safe heart rate zone during cardio sessions"
            ],
            'endurance': [
                "Build endurance gradually to prevent overuse injuries",
                "Include cross-training to avoid repetitive stress",
                "Monitor heart rate and stay within target zones",
                "Allow for recovery days between intense cardio sessions",
                "Stay properly hydrated during longer sessions"
            ],
            'mobility': [
                "Move slowly and deliberately through ranges of motion",
                "Never force a stretch - gentle pressure is sufficient",
                "Breathe deeply and consistently during stretching",
                "Warm up before deep stretching sessions",
                "Respect your current flexibility limits"
            ]
        }
        return safety_map.get(focus, [])

    def _get_difficulty_safety(self, preferences):
        """Get safety notes based on difficulty level"""
        if not preferences or not preferences.get('difficulty'):
            return []
        
        difficulty = preferences['difficulty'].lower()
        difficulty_map = {
            'beginner': [
                "Start with lighter weights to master proper form first",
                "Don't compare yourself to experienced lifters - focus on your own progress",
                "Consistency is more important than intensity at this stage",
                "Focus on learning proper technique before increasing weight",
                "Take longer rest periods between sets as needed"
            ],
            'intermediate': [
                "Periodize your training to avoid plateaus",
                "Include variety to prevent adaptation and keep progress steady",
                "Listen to your body for signs of overtraining",
                "Consider tracking your workouts to monitor progress",
                "Balance intensity with adequate recovery"
            ],
            'advanced': [
                "Incorporate deload weeks every 4-8 weeks to prevent overtraining",
                "Monitor for signs of overuse injuries and address them early",
                "Consider working with a coach for advanced techniques and form checks",
                "Pay attention to recovery as much as training intensity",
                "Be mindful of joint health with high volume training"
            ]
        }
        return difficulty_map.get(difficulty, [])

    def _get_equipment_safety(self, preferences):
        """Get safety notes based on equipment used"""
        if not preferences or not preferences.get('equipment'):
            return []
        
        equipment_notes = []
        equipment = preferences['equipment']
        
        if isinstance(equipment, str):
            equipment = equipment.lower()
        elif isinstance(equipment, list):
            equipment = ' '.join(equipment).lower()
        else:
            return []
        
        if 'dumbbell' in equipment:
            equipment_notes.extend([
                "When using heavy dumbbells, ensure clear space around you",
                "Control dumbbells throughout the entire range of motion",
                "Use a bench that can support your weight and the dumbbells"
            ])
        
        if 'barbell' in equipment:
            equipment_notes.extend([
                "Use collars on barbells to prevent plates from sliding",
                "Learn proper barbell lifting techniques to avoid back injuries",
                "Use power racks for heavy squats and bench presses",
                "Always warm up with lighter weights before heavy barbell work"
            ])
        
        if 'bodyweight' in equipment:
            equipment_notes.extend([
                "For bodyweight exercises, ensure proper surface and space",
                "Use mats for floor exercises to protect joints",
                "Progress gradually with bodyweight exercises to build strength safely"
            ])
        
        if 'resistance band' in equipment:
            equipment_notes.extend([
                "Check bands for wear and tear before each use",
                "Secure bands properly to avoid snapping",
                "Control the tension throughout the entire movement"
            ])
        
        if 'kettlebell' in equipment:
            equipment_notes.extend([
                "Learn proper kettlebell swinging technique to protect your back",
                "Start with lighter kettlebells to master form",
                "Ensure clear overhead space for kettlebell exercises"
            ])
        
        return equipment_notes
    
    def _format_exercise_list(self, exercises):
        """Better formatted exercise list for the LLM"""
        if not exercises:
            return "No exercises available with current filters."
        
        exercise_list = "AVAILABLE EXERCISES (filtered by user preferences):\n\n"
        
        # Group by category for better organization
        categorized = {}
        for exercise in exercises:
            category = exercise.get('category', 'general').title()
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(exercise)
        
        for category, category_exercises in categorized.items():
            exercise_list += f"=== {category} ===\n"
            for i, exercise in enumerate(category_exercises, 1):
                exercise_list += f"{i}. {exercise['name']}\n"
                exercise_list += f"   Primary Muscles: {exercise.get('muscle_groups', 'Various')}\n"
                exercise_list += f"   Equipment: {exercise.get('equipment', 'Bodyweight')}\n"
                exercise_list += f"   Difficulty: {exercise.get('difficulty', 'Intermediate')}\n"
                exercise_list += f"   Suggested: {exercise.get('sets_reps', '3 sets of 8-12 reps')}\n"
                
                # Include key instructions (truncated if too long)
                instructions = exercise.get('instructions', '')
                if instructions and len(instructions) > 100:
                    instructions = instructions[:100] + "..."
                if instructions:
                    exercise_list += f"   Key Point: {instructions}\n"
                
                exercise_list += "\n"
        
        return exercise_list
