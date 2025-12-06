from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, BooleanField, SubmitField, SelectMultipleField
from wtforms.validators import DataRequired, Email, Length, ValidationError
from dotenv import load_dotenv
import os
import json
from agents.goal_setter import GoalSetterAgent
from agents.exercise_planner import ExercisePlannerAgent
from agents.safety_checker import SafetyCheckerAgent
from agents.progress_evaluator import ProgressEvaluatorAgent
from tools.database import save_workout_plan, save_progress_evaluation, get_database_client
from tools.user_model import User
from tools.workout_plan_model import WorkoutPlan
from werkzeug.security import generate_password_hash, check_password_hash

# Load environment variables
load_dotenv()

app = Flask(__name__)
# SIMPLE CORS CONFIGURATION - This should work
CORS(app, supports_credentials=True)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'supersecretkey')

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Initialize agents
goal_setter = GoalSetterAgent()
exercise_planner = ExercisePlannerAgent()
safety_checker = SafetyCheckerAgent()
progress_evaluator = ProgressEvaluatorAgent()

# SIMPLIFIED FORMS - Remove complex validation that might be causing issues
class RegistrationForm(FlaskForm):
    class Meta:
        csrf = False
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    name = StringField('Name', validators=[DataRequired()])
    fitness_level = SelectField('Fitness Level', choices=[('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced')])
    equipment = SelectMultipleField('Equipment', choices=[('dumbbells', 'Dumbbells'), ('bodyweight', 'Bodyweight'), ('gym', 'Gym')])
    goals = SelectMultipleField('Goals', choices=[('weight loss', 'Weight Loss'), ('muscle gain', 'Muscle Gain'), ('endurance', 'Endurance')])

class LoginForm(FlaskForm):
    class Meta:
        csrf = False
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')

@app.route('/api/register', methods=['POST', 'OPTIONS'])
def register():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        data = request.get_json()
        if data is None:
            return jsonify({'status': 'error', 'message': 'Invalid JSON'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': 'Invalid JSON format'}), 400
    
    # VALIDATE REQUIRED FIELDS
    required_fields = ['email', 'password', 'name']
    missing_fields = [field for field in required_fields if not data.get(field)]
    
    if missing_fields:
        error_msg = f'Missing required fields: {", ".join(missing_fields)}'
        return jsonify({'status': 'error', 'message': error_msg}), 400
    
    # Validate email format
    if '@' not in data.get('email', ''):
        return jsonify({'status': 'error', 'message': 'Invalid email format'}), 400
    
    # Validate password length
    if len(data.get('password', '')) < 6:
        return jsonify({'status': 'error', 'message': 'Password must be at least 6 characters'}), 400
    
    # Check for duplicate email
    if User.get_by_email(data.get('email')):
        return jsonify({'status': 'error', 'message': 'Email already registered'}), 400
    
    try:
        user = User.create(
            email=data.get('email'),
            password=data.get('password'),
            name=data.get('name'),
            fitness_level=data.get('fitness_level', 'beginner'),
            equipment=','.join(data.get('equipment', [])),
            goals=','.join(data.get('goals', []))
        )
        
        # Log in the user after registration
        login_user(user)
        
        return jsonify({
            'status': 'success', 
            'message': 'Account created successfully!', 
            'user_id': user.id,
            'name': user.name,
            'email': user.email
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Registration error: {str(e)}'}), 500

@app.route('/api/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        data = request.get_json()
        if data is None:
            return jsonify({'status': 'error', 'message': 'Invalid JSON'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': 'Invalid JSON format'}), 400
    
    # SIMPLIFIED VALIDATION
    if not data.get('email') or not data.get('password'):
        return jsonify({'status': 'error', 'message': 'Email and password are required'}), 400
    
    user = User.get_by_email(data.get('email'))
    
    if not user or not user.check_password(data.get('password')):
        return jsonify({'status': 'error', 'message': 'Invalid email or password'}), 401
    
    login_user(user, remember=data.get('remember', False))
    
    try:
        user.update_last_login()
    except Exception as e:
        pass
    
    return jsonify({
        'status': 'success', 
        'message': 'Logged in successfully', 
        'user_id': user.id, 
        'name': user.name,
        'email': user.email
    })

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    try:
        logout_user()
        return jsonify({'status': 'success', 'message': 'Logged out successfully'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': 'Logout failed'}), 500

@app.route('/api/profile', methods=['GET'])
@login_required
def get_profile():
    try:
        user = current_user
        
        return jsonify({
            'status': 'success',
            'profile': {
                'email': user.email,
                'name': user.name,
                'fitness_level': user.fitness_level,
                'equipment': user.equipment.split(',') if user.equipment else [],
                'goals': user.goals.split(',') if user.goals else []
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': 'Failed to fetch profile'}), 500

@app.route('/api/profile', methods=['PUT'])
@login_required
def update_profile():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
        user = current_user
        success = user.update_profile(
            name=data.get('name', user.name),
            fitness_level=data.get('fitness_level', user.fitness_level),
            equipment=','.join(data.get('equipment', [])),
            goals=','.join(data.get('goals', []))
        )
        
        if success:
            return jsonify({
                'status': 'success', 
                'message': 'Profile updated successfully'
            })
        else:
            return jsonify({'status': 'error', 'message': 'Failed to update profile'}), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Profile update error: {str(e)}'}), 500

@app.route('/api/generate-plan', methods=['POST', 'OPTIONS'])
def generate_plan():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
        
    try:
        data = request.get_json()
        
        if not data or 'goal' not in data:
            return jsonify({'success': False, 'error': 'Goal is required'}), 400
        
        goal = data['goal']
        preferences = data.get('preferences', {})
        
        # Use exercise planner to create the plan - this returns the NEW format
        plan_result = exercise_planner.create_plan(goal, preferences)
        
        # Save workout plan to database for all users
        try:
            if current_user.is_authenticated:
                user_id = current_user.id
            else:
                # For guest users, generate a unique session-based ID
                import uuid
                if 'guest_id' not in session:
                    session['guest_id'] = str(uuid.uuid4())[:8]
                user_id = f"guest_{session['guest_id']}"
            
            # Create workout plan using the new WorkoutPlan model
            workout_plan = WorkoutPlan.create(
                user_id=user_id,
                goal=goal,
                generated_plan=plan_result.get('plan_data', plan_result),  # Handle both formats
                safety_notes=plan_result.get('safety_notes', '')
            )
            
        except Exception as save_error:
            # Continue execution even if save fails
            pass
        
        # Return the plan in the NEW format that frontend expects
        return jsonify(plan_result)
        
    except Exception as e:
        return jsonify({
            'success': False, 
            'error': f'Failed to generate plan: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"})

@app.route('/api/health', methods=['GET'])
def api_health_check():
    return jsonify({"status": "healthy", "message": "API is running"})

@app.route('/api/airtable-health', methods=['GET'])
def airtable_health():
    client = get_database_client()
    return jsonify(client.airtable_health())

@app.route('/api/check-session', methods=['GET'])
def check_session():
    """Check if user has active session"""
    if current_user.is_authenticated:
        return jsonify({
            'status': 'authenticated',
            'user_id': current_user.id,
            'email': current_user.email
        })
    else:
        return jsonify({
            'status': 'not_authenticated',
            'message': 'No active session'
        }), 401

@app.route('/api/save-plan', methods=['POST', 'OPTIONS'])
def save_plan():
    """Save a new workout plan for the current user (authenticated or guest)."""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['goal', 'generated_plan']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                'status': 'error', 
                'message': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        if current_user.is_authenticated:
            user_id = current_user.id
        else:
            import uuid
            if 'guest_id' not in session:
                session['guest_id'] = str(uuid.uuid4())[:8]
            user_id = f"guest_{session['guest_id']}"
        
        # Create the workout plan
        workout_plan = WorkoutPlan.create(
            user_id=user_id,
            goal=data.get('goal'),
            generated_plan=data.get('generated_plan'),
            safety_notes=data.get('safety_notes', '')
        )
        
        return jsonify({
            'status': 'success',
            'message': 'Workout plan saved successfully',
            'plan_id': workout_plan.id,
            'plan': workout_plan.to_dict()
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to save workout plan: {str(e)}'
        }), 500

@app.route('/api/get-plans', methods=['GET', 'OPTIONS'])
def get_plans():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        from tools.workout_plan_model import WorkoutPlan
        plans = WorkoutPlan.get_user_plans()  
        
        plans_data = [plan.to_dict() for plan in plans]
        return jsonify({
            'status': 'success',
            'plans': plans_data,
            'count': len(plans_data)
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/get-plan/<plan_id>', methods=['GET', 'OPTIONS'])
def get_plan(plan_id):
    """Retrieve a specific workout plan by ID."""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        # Get the workout plan by ID
        workout_plan = WorkoutPlan.get_by_id(plan_id)
        
        if workout_plan:
            return jsonify({
                'status': 'success',
                'plan': workout_plan.to_dict()
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Workout plan not found'
            }), 404
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to retrieve workout plan: {str(e)}'
        }), 500

@app.route('/api/delete-plan/<plan_id>', methods=['DELETE', 'OPTIONS'])
def delete_plan(plan_id):
    """Delete a workout plan by ID."""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        workout_plan = WorkoutPlan.get_by_id(plan_id)
        
        if not workout_plan:
            return jsonify({
                'status': 'error',
                'message': 'Workout plan not found'
            }), 404
        
        success = WorkoutPlan.delete(plan_id)
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'Workout plan deleted successfully',
                'deleted_plan_id': plan_id
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to delete workout plan'
            }), 500
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to delete workout plan: {str(e)}'
        }), 500
    
@app.route('/api/check-safety', methods=['POST', 'OPTIONS'])
def check_safety():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        data = request.get_json()
        
        if not data or 'goal' not in data or 'exercise_plan' not in data:
            return jsonify({'success': False, 'error': 'Goal and exercise plan are required'}), 400
        
        goal = data['goal']
        exercise_plan = data['exercise_plan']
        
        # Use safety checker to analyze the plan
        safety_message = safety_checker.check_safety(goal, exercise_plan)
        
        return jsonify({
            'success': True,
            'safety_message': safety_message
        })
        
    except Exception as e:
        return jsonify({
            'success': False, 
            'error': f'Failed to perform safety check: {str(e)}'
        }), 500    
    
@app.route('/api/evaluate-progress', methods=['POST', 'OPTIONS'])
def evaluate_progress():
    """Evaluate user’s workout progress using AI feedback."""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200

    try:
        # Check authentication
        if not current_user.is_authenticated:
            return jsonify({
                'success': False,
                'error': 'Authentication required'
            }), 401

        user_id = current_user.id
        data = request.get_json()

        if not data or 'progress_data' not in data:
            return jsonify({'success': False, 'error': 'progress_data is required'}), 400

        progress_data = data.get('progress_data')
        workout_plan = data.get('workout_plan')

        # Retrieve recent workouts
        recent_workouts = WorkoutPlan.get_user_recent_plans(user_id, limit=5)

        context = {
            'user_id': user_id,
            'progress_data': progress_data,
            'workout_plan': workout_plan,
            'recent_workouts_count': len(recent_workouts),
            'evaluation_date': datetime.utcnow().isoformat()
        }

        # Use progress evaluator to analyze progress
        eval_result = progress_evaluator.analyze_progress(context)

        # Save evaluation
        save_progress_evaluation(user_id, eval_result)

        return jsonify({
            'success': True,
            'eval_result': eval_result,
            'message': 'Progress evaluated successfully'
        }), 200

    except Exception as e:
        print(f'❌ Evaluate progress error: {str(e)}')
        return jsonify({
            'success': False,
            'error': f'Failed to evaluate progress: {str(e)}'
        }), 500 

@app.route('/api/display-workout-plan', methods=['POST', 'OPTIONS'])
def display_workout_plan():
    """Display workout plan with personalized message based on user input."""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200

    try:
        data = request.get_json()
        if not data or 'workout_plan' not in data or 'user_input' not in data:
            return jsonify({
                'success': False,
                'error': 'Both workout_plan and user_input are required'
            }), 400

        workout_plan = data['workout_plan']
        user_input = data['user_input']

        # Use progress evaluator agent to generate messages
        display_message = progress_evaluator.display_workout_plan_message(workout_plan, user_input)
        personalized_message = progress_evaluator.generate_personalized_message(workout_plan, user_input)

        # Extract summary details safely
        plan_data = workout_plan.get('plan_data', {})
        summary = plan_data.get('summary', {})
        metadata = plan_data.get('metadata', {})

        return jsonify({
            'success': True,
            'display_message': display_message,
            'personalized_message': personalized_message,
            'workout_plan_summary': {
                'goal': metadata.get('goal', 'N/A'),
                'focus': summary.get('focus', 'N/A'),
                'frequency': summary.get('frequency', 'N/A')
            }
        }), 200

    except Exception as e:
        print(f'❌ Display workout plan error: {str(e)}')
        return jsonify({
            'success': False,
            'error': f'Failed to display workout plan: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
