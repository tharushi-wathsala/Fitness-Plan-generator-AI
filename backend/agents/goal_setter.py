"""
Enhanced Goal Setter Agent - Clarifies vague fitness goals into SMART objectives.
Returns a clean, clarified goal string for the Exercise Planner Agent.
"""

from tools.llm_client import ask_llama
import re
import logging

class GoalSetterAgent:
    def __init__(self, debug_mode=False):
        """
        Initialize the Enhanced Goal Setter Agent.
        
        Args:
            debug_mode (bool): Enable detailed logging and validation output
        """
        self.debug_mode = debug_mode
        self.quality_threshold = 0.7  # Minimum quality score for acceptance
        
        if debug_mode:
            logging.basicConfig(level=logging.DEBUG)
            self.logger = logging.getLogger(__name__)
    
    def clarify_goal(self, vague_goal):
        """
        Take a vague fitness goal and clarify it into a specific, actionable objective.
        
        Args:
            vague_goal (str): The user's vague fitness goal
            
        Returns:
            str: The clarified SMART goal (clean string for Exercise Planner)
        """
        if self.debug_mode:
            self.logger.debug(f"Processing vague goal: {vague_goal}")
        
        # Comprehensive goal analysis
        goal_analysis = self._comprehensive_goal_analysis(vague_goal)
        
        if self.debug_mode:
            self.logger.debug(f"Goal analysis: {goal_analysis}")
        
        # Generate structured prompt based on analysis
        prompt = self._build_structured_prompt(vague_goal, goal_analysis)
        
        try:
            # Get LLM response with optimized parameters
            raw_response = ask_llama(
                prompt=prompt,
                max_tokens=150,
                temperature=0.3  # Lower temperature for more consistent outputs
            )
            
            if self.debug_mode:
                self.logger.debug(f"Raw LLM response: {raw_response}")
            
            # Multi-stage cleaning and validation
            cleaned_goal = self._aggressive_clean_response(raw_response)
            validated_goal = self._validate_and_fix_goal(cleaned_goal, vague_goal, goal_analysis)
            
            # Quality assessment
            quality_score = self._assess_goal_quality(validated_goal, goal_analysis)
            
            if self.debug_mode:
                self.logger.debug(f"Quality score: {quality_score:.2f}")
            
            # Fallback if quality is poor
            if quality_score < self.quality_threshold:
                if self.debug_mode:
                    self.logger.warning(f"Low quality score ({quality_score:.2f}), using fallback")
                validated_goal = self._context_aware_fallback(vague_goal, goal_analysis)
            
            final_goal = self._final_cleanup(validated_goal)
            
            if self.debug_mode:
                self.logger.info(f"Final clarified goal: {final_goal}")
            
            return final_goal
            
        except Exception as e:
            if self.debug_mode:
                self.logger.error(f"LLM processing failed: {e}")
            # Enhanced fallback with context awareness
            return self._context_aware_fallback(vague_goal, goal_analysis)
    
    def _comprehensive_goal_analysis(self, vague_goal):
        """Advanced analysis to understand goal context, intensity, and specifics."""
        goal_lower = vague_goal.lower()
        
        analysis = {
            'goal_type': 'general_fitness',
            'intensity_level': 'moderate',
            'body_parts': [],
            'equipment_hints': [],
            'timeframe': None,
            'metrics_present': False,
            'specificity_score': 0.0,
            'has_numbers': bool(re.search(r'\d+', goal_lower)),
            'has_timeframe': bool(re.search(r'\b(\d+\s*(week|month|day|year)s?)\b', goal_lower)),
            'intent_keywords': [],
            'urgency_indicators': []
        }
        
        # Enhanced goal type classification
        goal_patterns = {
            'weight_loss': [
                'lose weight', 'slim down', 'burn fat', 'weight loss', 'get lean', 
                'drop pounds', 'reduce weight', 'shred', 'cutting'
            ],
            'muscle_gain': [
                'build muscle', 'get bigger', 'gain mass', 'bulk up', 'strength',
                'get stronger', 'muscle growth', 'size increase', 'pack on muscle'
            ],
            'endurance': [
                'improve endurance', 'better stamina', 'cardiovascular', 'run longer',
                'cardio health', 'aerobic fitness', 'lasting power', 'stamina'
            ],
            'toning': [
                'tone up', 'get toned', 'define muscles', 'sculpt', 'firm up',
                'body shaping', 'muscle definition', 'lean look'
            ],
            'strength': [
                'increase strength', 'lift heavier', 'power lifting', 'stronger',
                'max strength', 'power improvement'
            ],
            'flexibility': [
                'improve flexibility', 'more flexible', 'bend better', 'mobility',
                'stretching', 'yoga goals', 'range of motion'
            ],
            'sports_performance': [
                'sports performance', 'athletic', 'game ready', 'sport specific',
                'competition ready', 'athletic training'
            ]
        }
        
        # Find primary goal type
        max_matches = 0
        for goal_type, keywords in goal_patterns.items():
            matches = sum(1 for keyword in keywords if keyword in goal_lower)
            if matches > max_matches:
                max_matches = matches
                analysis['goal_type'] = goal_type
                analysis['intent_keywords'] = [k for k in keywords if k in goal_lower]
        
        # Detect intensity level
        intensity_indicators = {
            'high': ['extreme', 'intense', 'hardcore', 'maximum', 'peak', 'elite', 'advanced'],
            'moderate': ['moderate', 'consistent', 'regular', 'steady', 'maintain'],
            'low': ['light', 'easy', 'beginner', 'gentle', 'slow', 'basic']
        }
        
        for level, indicators in intensity_indicators.items():
            if any(indicator in goal_lower for indicator in indicators):
                analysis['intensity_level'] = level
                break
        
        # Extract body parts
        body_parts = [
            'arms', 'legs', 'chest', 'back', 'shoulders', 'abs', 'core', 'glutes',
            'biceps', 'triceps', 'quads', 'hamstrings', 'calves', 'forearms'
        ]
        analysis['body_parts'] = [part for part in body_parts if part in goal_lower]
        
        # Detect equipment hints
        equipment_terms = [
            'dumbbell', 'barbell', 'machine', 'bodyweight', 'resistance band',
            'kettlebell', 'pull-up', 'push-up', 'squat', 'deadlift', 'bench'
        ]
        analysis['equipment_hints'] = [eq for eq in equipment_terms if eq in goal_lower]
        
        # Extract timeframe
        timeframe_match = re.search(r'(\d+)\s*(week|month|day|year)s?', goal_lower)
        if timeframe_match:
            analysis['timeframe'] = {
                'number': timeframe_match.group(1),
                'unit': timeframe_match.group(2)
            }
        
        # Detect urgency
        urgency_words = ['quick', 'fast', 'soon', 'immediate', 'rapid', 'asap']
        analysis['urgency_indicators'] = [word for word in urgency_words if word in goal_lower]
        
        # Calculate specificity score
        analysis['specificity_score'] = self._calculate_specificity_score(analysis)
        
        return analysis
    
    def _calculate_specificity_score(self, analysis):
        """Calculate how specific the original goal appears to be."""
        score = 0.0
        
        # Base score for having any goal
        score += 0.1
        
        # Points for specific elements
        if analysis['has_numbers']:
            score += 0.2
        if analysis['has_timeframe']:
            score += 0.2
        if analysis['body_parts']:
            score += 0.15
        if analysis['equipment_hints']:
            score += 0.15
        if len(analysis['intent_keywords']) > 1:
            score += 0.1
        if analysis['urgency_indicators']:
            score += 0.1
        
        return min(score, 1.0)
    
    def _build_structured_prompt(self, vague_goal, analysis):
        """Build a highly structured prompt for consistent LLM outputs."""
        
        # Template based on goal type
        goal_templates = {
            'weight_loss': "Lose {amount} through {method} {frequency} for {timeframe}",
            'muscle_gain': "Gain {amount} of muscle mass by {method} {frequency} for {timeframe}",
            'endurance': "Improve {metric} by {amount} through {method} {frequency} for {timeframe}",
            'toning': "Achieve {outcome} through {method} {frequency} for {timeframe}",
            'strength': "Increase {exercise} by {amount} through {method} {frequency} for {timeframe}",
            'flexibility': "Improve {aspect} by {amount} through {method} {frequency} for {timeframe}",
            'sports_performance': "Enhance {sport_skill} by {amount} through {method} {frequency} for {timeframe}",
            'general_fitness': "Improve {aspect} through {method} {frequency} for {timeframe}"
        }
        
        template = goal_templates.get(analysis['goal_type'], goal_templates['general_fitness'])
        
        # Context about the user's specific hints
        context_parts = []
        if analysis['body_parts']:
            context_parts.append(f"focus on {', '.join(analysis['body_parts'])}")
        if analysis['equipment_hints']:
            context_parts.append(f"using {', '.join(analysis['equipment_hints'])}")
        if analysis['intensity_level'] != 'moderate':
            context_parts.append(f"with {analysis['intensity_level']} intensity")
        
        context_str = " and ".join(context_parts) if context_parts else "balanced approach"
        
        prompt = f"""
ROLE: You are an expert fitness coach specializing in creating SMART (Specific, Measurable, Achievable, Relevant, Time-bound) goals.

TASK: Transform the vague fitness goal into a clear, actionable SMART goal.

USER'S GOAL: "{vague_goal}"

CONTEXT ANALYSIS:
- Primary Goal Type: {analysis['goal_type'].replace('_', ' ').title()}
- Detected Elements: {', '.join(analysis['intent_keywords'])}
- {f"Timeframe Hint: {analysis['timeframe']['number']} {analysis['timeframe']['unit']}s" if analysis['timeframe'] else "No timeframe specified"}
- {f"Body Focus: {', '.join(analysis['body_parts'])}" if analysis['body_parts'] else "Full body focus"}
- Intensity Level: {analysis['intensity_level']}

STRUCTURE TEMPLATE: {template}

REQUIREMENTS:
1. MUST include specific metrics (weight, measurements, performance numbers)
2. MUST include clear timeframe (4-12 weeks if not specified)
3. MUST include frequency (2-5 times per week)
4. MUST include measurable outcomes
5. MUST be realistic for beginner/intermediate level
6. MUST incorporate: {context_str}

EXCELLENT EXAMPLES:
- "Lose 8 pounds in 8 weeks through strength training 3x/week and cardio 2x/week"
- "Increase bench press by 20% and complete 3 sets of 12 pushups within 6 weeks"
- "Run 5km without stopping and reduce mile time by 45 seconds within 8 weeks"
- "Gain 5 pounds of muscle mass through full-body workouts 4x/week for 10 weeks"

POOR EXAMPLES (avoid these):
- "Get fit" (too vague)
- "Lose weight fast" (no metrics)
- "Build muscle" (no specifics)
- "Just give me a workout plan" (not a goal)

CRITICAL: Return ONLY the goal statement itself. No explanations, no labels, no markdown, no additional text.

Now create the SMART goal for: "{vague_goal}"
"""
        return prompt
    
    def _aggressive_clean_response(self, response):
        """Multi-stage cleaning to extract only the goal statement."""
        if not response:
            return ""
        
        # Stage 1: Basic cleaning
        clean = response.strip()
        
        # Stage 2: Remove common prefixes and labels
        prefixes = [
            r'^clarified goal:\s*',
            r'^smart goal:\s*', 
            r'^goal:\s*',
            r'^response:\s*',
            r'^here(?:[\'`]?s)?\s*(?:the)?\s*(?:goal)?:\s*',
            r'^i\s*(?:would\s*)?(?:suggest|recommend):\s*',
            r'^based\s+on.*?:\s*'
        ]
        
        for pattern in prefixes:
            clean = re.sub(pattern, '', clean, flags=re.IGNORECASE)
        
        # Stage 3: Remove quotation marks and parentheses content
        clean = clean.strip('"\'\u201c\u201d')
        clean = re.sub(r'\([^)]*\)', '', clean)  # Remove parenthetical asides
        
        # Stage 4: Extract first complete thought (usually the goal)
        sentences = re.split(r'[.!?]+', clean)
        if sentences:
            # Take the first meaningful sentence
            first_sentence = sentences[0].strip()
            if len(first_sentence) > 15:  # Minimum meaningful length
                clean = first_sentence + ('.' if not first_sentence.endswith('.') else '')
        
        # Stage 5: Remove any remaining explanatory phrases
        explanatory_phrases = [
            r'\s*this\s+goal\s+aims\s+to.*$',
            r'\s*which\s+will\s+help.*$',
            r'\s*by\s+following.*$',
            r'\s*remember\s+to.*$',
            r'\s*this\s+should\s+be.*$',
            r'\s*it\s+is\s+important.*$'
        ]
        
        for pattern in explanatory_phrases:
            clean = re.sub(pattern, '', clean, flags=re.IGNORECASE)
        
        return clean.strip()
    
    def _validate_and_fix_goal(self, goal, original_goal, analysis):
        """Validate the goal against SMART criteria and fix common issues."""
        if not goal or len(goal) < 10:
            return self._context_aware_fallback(original_goal, analysis)
        
        # Check for SMART criteria
        has_number = bool(re.search(r'\d+', goal))
        has_timeframe = bool(re.search(r'\b(\d+\s*(week|month|day)s?)\b', goal.lower()))
        has_frequency = bool(re.search(r'\b(\d+\s*times?\s*per|\d+\s*x\s*per|\d+\s*days?\s*per)\b', goal.lower()))
        
        # If missing critical elements, enhance the goal
        if not has_number or not has_timeframe or not has_frequency:
            enhanced_goal = self._enhance_goal_structure(goal, analysis)
            if enhanced_goal != goal:
                return enhanced_goal
        
        return goal
    
    def _enhance_goal_structure(self, goal, analysis):
        """Add missing SMART elements to the goal."""
        enhanced = goal
        
        # Add timeframe if missing
        if not re.search(r'\b(\d+\s*(week|month|day)s?)\b', goal.lower()):
            default_timeframe = "8 weeks"
            if analysis['urgency_indicators']:
                default_timeframe = "4 weeks"
            enhanced = enhanced.rstrip('.') + f" within {default_timeframe}"
        
        # Add frequency if missing
        if not re.search(r'\b(\d+\s*times?\s*per|\d+\s*x\s*per|\d+\s*days?\s*per)\b', goal.lower()):
            frequency = "3 times per week"
            if analysis['intensity_level'] == 'high':
                frequency = "4 times per week"
            elif analysis['intensity_level'] == 'low':
                frequency = "2 times per week"
            
            enhanced = enhanced.rstrip('.') + f" through structured workouts {frequency}"
        
        # Ensure there's at least one number/metric
        if not re.search(r'\d+', enhanced):
            # Add a reasonable metric based on goal type
            metrics = {
                'weight_loss': "lose 1-2 pounds per week",
                'muscle_gain': "gain 3-5 pounds of muscle",
                'endurance': "improve endurance by 25%", 
                'toning': "reduce body fat by 3%",
                'strength': "increase strength by 20%",
                'general_fitness': "improve overall fitness metrics by 15%"
            }
            
            metric = metrics.get(analysis['goal_type'], "achieve measurable progress")
            enhanced = metric + " " + enhanced
        
        return enhanced
    
    def _assess_goal_quality(self, goal, analysis):
        """Assess the quality of the clarified goal."""
        score = 0.0
        
        # Length check (not too short, not too long)
        if 20 <= len(goal) <= 200:
            score += 0.2
        
        # SMART criteria checks
        if re.search(r'\d+', goal):  # Specific numbers
            score += 0.2
        if re.search(r'\b(week|month|day)s?\b', goal.lower()):  # Time-bound
            score += 0.2
        if re.search(r'\b(times?|x|days?)\s*per\b', goal.lower()):  # Frequency
            score += 0.15
        if any(keyword in goal.lower() for keyword in analysis['intent_keywords']):  # Relevant
            score += 0.15
        if not re.search(r'\b(extremely|massive|huge)\b', goal.lower()):  # Achievable
            score += 0.1
        
        return score
    
    def _context_aware_fallback(self, vague_goal, analysis):
        """Generate fallback goals that incorporate context analysis."""
        
        # Base goals with context integration
        base_contexts = {
            'weight_loss': {
                'moderate': "Lose 1-2 pounds per week through cardio and strength training 3 times per week for 8 weeks",
                'high': "Lose 2-3 pounds per week through intense cardio 4x/week and strength training 3x/week for 6 weeks", 
                'low': "Lose 0.5-1 pound per week through light exercise 2 times per week for 10 weeks"
            },
            'muscle_gain': {
                'moderate': "Gain 3-5 pounds of muscle mass through full-body strength training 3 times per week for 8 weeks",
                'high': "Gain 5-7 pounds of muscle mass through split routine strength training 4-5 times per week for 10 weeks",
                'low': "Gain 2-3 pounds of muscle mass through basic strength training 2 times per week for 8 weeks"
            },
            'endurance': {
                'moderate': "Improve cardiovascular endurance by 25% through interval training 3 times per week for 6 weeks",
                'high': "Improve endurance capacity by 40% through high-intensity interval training 4 times per week for 8 weeks",
                'low': "Improve basic stamina by 15% through steady-state cardio 2 times per week for 6 weeks"
            },
            'general_fitness': {
                'moderate': "Improve overall fitness through balanced workouts 3 times per week for 6 weeks",
                'high': "Significantly enhance fitness levels through comprehensive training 4-5 times per week for 8 weeks", 
                'low': "Build foundational fitness through consistent exercise 2 times per week for 6 weeks"
            }
        }
        
        goal_type = analysis['goal_type']
        intensity = analysis['intensity_level']
        
        # Get appropriate base goal
        if goal_type in base_contexts:
            base_goal = base_contexts[goal_type].get(intensity, base_contexts[goal_type]['moderate'])
        else:
            base_goal = base_contexts['general_fitness'][intensity]
        
        # Customize based on analysis
        customized_goal = base_goal
        
        # Add body part focus if specified
        if analysis['body_parts']:
            body_focus = f" with emphasis on {', '.join(analysis['body_parts'])}"
            customized_goal = customized_goal.rstrip('.') + body_focus + "."
        
        # Adjust timeframe if hinted
        if analysis['timeframe']:
            num = analysis['timeframe']['number']
            unit = analysis['timeframe']['unit']
            customized_goal = re.sub(r'\d+\s*(week|month)s?', f'{num} {unit}s', customized_goal)
        
        return customized_goal
    
    def _final_cleanup(self, goal):
        """Final cleanup and formatting before returning."""
        if not goal:
            return "Improve overall fitness through structured workouts 3 times per week for 6 weeks"
        
        # Ensure proper capitalization and punctuation
        goal = goal.strip()
        if goal and goal[0].islower():
            goal = goal[0].upper() + goal[1:]
        if goal and not goal.endswith(('.', '!', '?')):
            goal = goal + '.'
        
        # Remove any extra whitespace
        goal = re.sub(r'\s+', ' ', goal)
        
        return goal
    
    def test_goal_clarification(self, test_goals=None):
        """Comprehensive testing method with quality assessment."""
        if test_goals is None:
            test_goals = [
                "I want to lose weight",
                "build muscle fast",
                "get fit for summer",
                "improve my running endurance for a 5k",
                "tone my arms and abs",
                "get stronger for football season",
                "just want to be healthier",
                "lose 10 pounds in 2 months",
                "improve flexibility for yoga",
                "build chest and shoulder muscles"
            ]
        
        print("Enhanced Goal Setter - Comprehensive Testing")
        print("=" * 70)
        
        results = []
        for i, goal in enumerate(test_goals, 1):
            print(f"\n{i}. ORIGINAL: {goal}")
            
            # Analyze original
            analysis = self._comprehensive_goal_analysis(goal)
            print(f"   ANALYSIS: {analysis['goal_type']} | {analysis['intensity_level']} intensity")
            if analysis['body_parts']:
                print(f"   BODY FOCUS: {', '.join(analysis['body_parts'])}")
            
            # Clarify goal
            clarified = self.clarify_goal(goal)
            quality = self._assess_goal_quality(clarified, analysis)
            
            print(f"   CLARIFIED: {clarified}")
            print(f"   QUALITY: {quality:.2f} | LENGTH: {len(clarified)} chars")
            
            results.append({
                'original': goal,
                'clarified': clarified,
                'quality': quality,
                'analysis': analysis
            })
        
        # Summary statistics
        avg_quality = sum(r['quality'] for r in results) / len(results)
        print(f"\nSUMMARY: Average quality score: {avg_quality:.2f}")
        
        return results

# Enhanced usage with testing
if __name__ == "__main__":
    # Initialize with debug mode for detailed output
    agent = GoalSetterAgent(debug_mode=True)
    
    # Run comprehensive tests
    test_results = agent.test_goal_clarification()
    
    print("\n" + "=" * 70)
    print("QUICK COMPATIBILITY CHECK WITH EXERCISE PLANNER:")
    print("=" * 70)
    
    # Quick compatibility verification
    sample_goals = [
        "I want to lose weight",
        "build muscle", 
        "improve cardio"
    ]
    
    for goal in sample_goals:
        clarified = agent.clarify_goal(goal)
        compatible = (20 <= len(clarified) <= 300 and 
                     any(word in clarified.lower() for word in ['week', 'month', 'day']) and
                     re.search(r'\d+', clarified))
        
        print(f"✓ '{goal}' → {len(clarified)} chars | SMART: {compatible}")