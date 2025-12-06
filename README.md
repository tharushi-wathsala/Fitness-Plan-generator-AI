# Fitness Plan Generator - AI-Powered Workout Planning System

A complete full-stack agentic AI system for generating personalized fitness plans using multiple AI agents powered by Groq's Llama 3 model.

## 🏗️ Architecture

This system consists of:

- **Backend**: Flask API with multiple AI agents
- **Frontend**: Vanilla JavaScript with Tailwind CSS
- **AI Agents**: Goal Setter, Exercise Planner, Safety Checker, Progress Evaluator
- **Data Source**: Airtable for exercise database with RAG (Retrieval-Augmented Generation)
- **Workout Plan Storage**: Airtable for storing generated workout plans

## 🤖 AI Agents

### 1. Goal Setter Agent
- Transforms vague fitness goals into SMART objectives using LLM clarification
- Performs comprehensive NLP analysis to detect goal type, intensity, and body focus
- Implements multi-stage validation with quality scoring and context-aware fallbacks
- Uses structured prompts to ensure consistent, clean LLM output formatting
- Features built-in testing suite for goal clarification quality verification

### 2. Exercise Planner Agent
- Analyzes fitness goals with NLP to determine focus, frequency, duration, and progression style
- Filters database exercises by user equipment preferences and difficulty levels
- Uses LLM to generate comprehensive workout plans based on analyzed goals and filtered exercises
- Creates structured plans with weekly schedules, sets/reps, and safety considerations
- Automatically extracts program duration from natural language goals

### 3. Safety Checker Agent
- Uses LLM for comprehensive safety analysis of fitness goals and exercise plans
- Validates user inputs and preferences to ensure data integrity before processing
- Conducts automated safety scans to detect missing warm-ups and rest days
- Implements ethical screening to flag unsafe practices and banned phrases
- Provides structured safety ratings and recommendations

### 4. Progress Evaluator Agent
- Uses LLM to evaluate user progress and provide detailed achievement analysis
- Generates adaptive workout recommendations based on progress data
- Extracts key metrics automatically (weight changes, performance improvements)
- Offers quick assessment feature for instant feedback without full LLM analysis
- Maintains backward compatibility while adding enhanced evaluation features

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Groq API key
- Airtable account (optional - fallback exercises included)

### Installation

1. **Setup:**
   ```bash
   python setup.py
   ```

2. Edit `.env` and add your API keys:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   AIRTABLE_API_KEY=your_airtable_api_key_here
   AIRTABLE_BASE_ID=your_airtable_base_id_here
   ```

### Running the Application

1. **Start the Flask backend:**
   ```bash
   cd backend
   python app.py
   ```
   The API will be available at `http://localhost:5000`

2. **Open the frontend:**
   - Open `frontend/index.html` in your web browser
   - Or serve it with a local server:
     ```bash
     cd frontend
     python -m http.server 8000
     ```
   - Then visit `http://localhost:8000`

## 🗄️ Airtable Setup

### Exercises Table
1. Table name: "Exercises"
2. Fields:
   - Name (Single line text)
   - Category (Single select: Strength, Cardio, Core, Flexibility)
   - Muscle Groups (Long text)
   - Equipment (Single line text)
   - Difficulty (Single select: Beginner, Intermediate, Advanced)
   - Instructions (Long text)
   - Sets/Reps (Single line text)
   - Notes (Long text)

### WorkoutPlan Table
1. Table name: "WorkoutPlan"
2. Fields:
   - goal (Single line text) - PRIMARY FIELD - The user's fitness goal
   - user_id (Single line text) - Linked to Users table
   - generated_plan (Long text) - The AI-generated workout plan
   - safety_notes (Long text) - Safety recommendations and notes
   - created_date (Date) - When the plan was created

### Project Structure
```
fitness-agent/
├── backend/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── goal_setter.py
│   │   ├── exercise_planner.py
│   │   ├── safety_checker.py
│   │   └── progress_evaluator.py
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── llm_client.py
│   │   ├── simple_storage.py
│   │   ├── user_model.py
│   │   └── workout_plan_model.py
│   ├── __init__.py
│   └── app.py
├── frontend/
│   ├── index.html
│   └── script.js
├── requirements.txt
├── env.example
├── .gitignore
└── README.md
```

"# Fitness-Plan-generator-AI" 
"# Fitness-Plan-generator-AI" 
"# Fitness-Plan-generator-AI" 
"# Fitness-Plan-generator-AI" 
