from datetime import datetime
import json
from typing import List, Dict, Optional
import os
from airtable import Airtable
from .simple_storage import get_simple_storage

class WorkoutPlan:
    """Model class for workout plans stored in Airtable."""
    
    def __init__(self, plan_id: str, user_id: str, goal: str, generated_plan: str, safety_notes: str, created_date: str):
        self.id = plan_id
        self.user_id = user_id
        self.goal = goal
        self.generated_plan = generated_plan
        self.safety_notes = safety_notes
        self.created_date = created_date

    @staticmethod
    def get_airtable():
        """Get Airtable client for WorkoutPlan table."""
        api_key = os.getenv('AIRTABLE_API_KEY')
        base_id = os.getenv('AIRTABLE_BASE_ID')
        table_name = os.getenv('AIRTABLE_WORKOUT_PLAN_TABLE', 'WorkoutPlan')
        return Airtable(base_id, table_name, api_key)
    
    @staticmethod
    def is_airtable_configured():
        """Check if Airtable is properly configured."""
        api_key = os.getenv('AIRTABLE_API_KEY')
        base_id = os.getenv('AIRTABLE_BASE_ID')
        
        # Check if credentials are set and not placeholder values
        if not api_key or not base_id:
            return False
        if api_key == 'your_airtable_api_key_here' or base_id == 'your_airtable_base_id_here':
            return False
        return True

    @classmethod
    def create(cls, user_id: str, goal: str, generated_plan: str, safety_notes: str = "") -> 'WorkoutPlan':
        """
        Create a new workout plan in Airtable or fallback storage.
        
        Args:
            user_id: ID of the user creating the plan
            goal: The user's fitness goal
            generated_plan: The generated workout plan (can be JSON string or dict)
            safety_notes: Safety recommendations and notes
            
        Returns:
            WorkoutPlan: The created workout plan instance
            
        Raises:
            Exception: If creation fails
        """
        # Convert generated_plan to string if it's a dict
        if isinstance(generated_plan, dict):
            generated_plan = json.dumps(generated_plan)
        
        # Check if Airtable is properly configured
        if cls.is_airtable_configured():
            try:
                table = cls.get_airtable()
                now = datetime.utcnow().isoformat()
                
                fields = {
                    'user_id': str(user_id),  # Ensure user_id is a string
                    'goal': goal,
                    'generated_plan': generated_plan,
                    'safety_notes': safety_notes,
                    'created_date': now
                }
                
                print(f"💾 Creating workout plan in Airtable for user {user_id}")
                print(f"📝 Plan data: {fields}")
                
                # Try to insert the record
                record = table.insert(fields)
                print(f"✅ WorkoutPlan created in Airtable: {record['id']}")
                
                return cls(
                    plan_id=record['id'],
                    user_id=user_id,
                    goal=goal,
                    generated_plan=generated_plan,
                    safety_notes=safety_notes,
                    created_date=now
                )
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Airtable error, falling back to simple storage: {error_msg}")
                
                # Provide specific guidance for common errors
                if "INVALID_VALUE_FOR_COLUMN" in error_msg:
                    print("💡 TIP: This error usually means a field is configured as 'Link to another record' in Airtable,")
                    print("   but you're trying to save text to it.")
                    # Try to identify which field is causing the issue
                    cls._debug_field_types(fields)
                elif "INVALID_PERMISSIONS_OR_MODEL_NOT_FOUND" in error_msg:
                    print("💡 TIP: Check that your API key has 'data.records:read' and 'data.records:write' scopes.")
                elif "Unprocessable Entity" in error_msg:
                    print("💡 TIP: Check your field types in Airtable. All fields should match the expected types.")
                
                # Fall through to simple storage
        else:
            print("⚠️ Airtable not configured, using simple storage")
        
        # Use simple storage as fallback
        try:
            simple_storage = get_simple_storage()
            plan_data = simple_storage.create_plan(user_id, goal, generated_plan, safety_notes)
            
            print(f"✅ WorkoutPlan created in simple storage: {plan_data['id']}")
            
            return cls(
                plan_id=plan_data['id'],
                user_id=user_id,
                goal=goal,
                generated_plan=generated_plan,
                safety_notes=safety_notes,
                created_date=plan_data['created_date']
            )
            
        except Exception as e:
            print(f"❌ Error creating workout plan in simple storage: {str(e)}")
            raise Exception(f"Failed to create workout plan: {str(e)}")

    @classmethod
    def _debug_field_types(cls, fields: Dict):
        """Debug field types to identify which field is causing the issue."""
        print("🔍 Debugging field types to identify the problematic field...")
        
        table = cls.get_airtable()
        
        # Test each field individually
        for field_name, field_value in fields.items():
            try:
                print(f"  Testing field '{field_name}' with value: {field_value[:50]}{'...' if len(str(field_value)) > 50 else ''}")
                test_fields = {field_name: field_value}
                table.insert({"fields": test_fields})
                print(f"    ✅ Field '{field_name}' is correctly configured")
            except Exception as field_error:
                error_str = str(field_error)
                print(f"    ❌ Field '{field_name}' is causing the issue: {error_str}")
                if "INVALID_VALUE_FOR_COLUMN" in error_str:
                    print(f"    💡 Field '{field_name}' is likely configured as 'Link to another record' in Airtable.")
                    print(f"    💡 Change this field to the appropriate text type in Airtable.")
                break  # Stop at the first problematic field

    @classmethod
    def get_user_plans(cls):
        table = cls.get_airtable()
        records = table.get_all()
        plans = []

        for record in records:
            fields = record['fields']
            plans.append(cls(
                plan_id=record['id'],
                user_id=fields.get('user_id', ''),
                goal=fields.get('goal', ''),
                generated_plan=fields.get('generated_plan', ''),
                safety_notes=fields.get('safety_notes', ''),
                created_date=fields.get('created_date', '')
        ))

        return plans 

    @classmethod
    def get_by_user_id(cls, user_id: str) -> List['WorkoutPlan']:
        """
        Retrieve all workout plans for a specific user.
        
        Args:
            user_id: The user's ID
            
        Returns:
            List[WorkoutPlan]: List of workout plans for the user
        """
        # Check if Airtable is properly configured
        if cls.is_airtable_configured():
            try:
                table = cls.get_airtable()
                
                # Search for all records with matching user_id
                records = table.search('user_id', str(user_id))  # Ensure user_id is a string
                
                plans = []
                for record in records:
                    fields = record['fields']
                    plan = cls(
                        plan_id=record['id'],
                        user_id=fields.get('user_id', ''),
                        goal=fields.get('goal', ''),
                        generated_plan=fields.get('generated_plan', ''),
                        safety_notes=fields.get('safety_notes', ''),
                        created_date=fields.get('created_date', '')
                    )
                    plans.append(plan)
                
                print(f"📋 Found {len(plans)} workout plans in Airtable for user {user_id}")
                return plans
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Airtable error, falling back to simple storage: {error_msg}")
                
                # Provide specific guidance for common errors
                if "INVALID_VALUE_FOR_COLUMN" in error_msg:
                    print("💡 TIP: This error usually means a field is configured as 'Link to another record' in Airtable,")
                    print("   but you're trying to save text to it. Check that your 'user_id' field is 'Single line text'.")
                elif "INVALID_PERMISSIONS_OR_MODEL_NOT_FOUND" in error_msg:
                    print("💡 TIP: Check that your API key has 'data.records:read' and 'data.records:write' scopes.")
                
                # Fall through to simple storage
        else:
            print("⚠️ Airtable not configured, using simple storage")
        
        # Use simple storage as fallback
        try:
            simple_storage = get_simple_storage()
            plan_data_list = simple_storage.get_plans_by_user(user_id)
            
            plans = []
            for plan_data in plan_data_list:
                plan = cls(
                    plan_id=plan_data['id'],
                    user_id=plan_data['user_id'],
                    goal=plan_data['goal'],
                    generated_plan=plan_data['generated_plan'],
                    safety_notes=plan_data['safety_notes'],
                    created_date=plan_data['created_date']
                )
                plans.append(plan)
            
            print(f"📋 Found {len(plans)} workout plans in simple storage for user {user_id}")
            return plans
            
        except Exception as e:
            print(f"❌ Error retrieving workout plans from simple storage: {str(e)}")
            return []

    @classmethod
    def get_by_id(cls, plan_id: str) -> Optional['WorkoutPlan']:
        """
        Retrieve a specific workout plan by ID.
        
        Args:
            plan_id: The plan's ID
            
        Returns:
            WorkoutPlan or None: The workout plan if found
        """
        # Check if Airtable is properly configured
        if cls.is_airtable_configured():
            try:
                table = cls.get_airtable()
                record = table.get(plan_id)
                
                if record:
                    fields = record['fields']
                    return cls(
                        plan_id=record['id'],
                        user_id=fields.get('user_id', ''),
                        goal=fields.get('goal', ''),
                        generated_plan=fields.get('generated_plan', ''),
                        safety_notes=fields.get('safety_notes', ''),
                        created_date=fields.get('created_date', '')
                    )
                return None
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Airtable error retrieving plan {plan_id}: {error_msg}")
                
                # Provide specific guidance for common errors
                if "INVALID_VALUE_FOR_COLUMN" in error_msg:
                    print("💡 TIP: This error usually means a field is configured as 'Link to another record' in Airtable,")
                    print("   but you're trying to save text to it. Check that your 'user_id' field is 'Single line text'.")
                elif "INVALID_PERMISSIONS_OR_MODEL_NOT_FOUND" in error_msg:
                    print("💡 TIP: Check that your API key has 'data.records:read' and 'data.records:write' scopes.")
                
                # Fall through to simple storage
        else:
            print("⚠️ Airtable not configured for single plan retrieval")
        
        # Use simple storage as fallback
        try:
            simple_storage = get_simple_storage()
            plan_data = simple_storage.get_plan_by_id(plan_id)
            
            if plan_data:
                return cls(
                    plan_id=plan_data['id'],
                    user_id=plan_data['user_id'],
                    goal=plan_data['goal'],
                    generated_plan=plan_data['generated_plan'],
                    safety_notes=plan_data['safety_notes'],
                    created_date=plan_data['created_date']
                )
            return None
            
        except Exception as e:
            print(f"❌ Error retrieving workout plan {plan_id} from simple storage: {str(e)}")
            return None

    def to_dict(self) -> Dict:
        """Convert the workout plan to a dictionary for JSON serialization."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'goal': self.goal,
            'generated_plan': self.generated_plan,
            'safety_notes': self.safety_notes,
            'created_date': self.created_date
        }

    def update(self, goal: str = None, generated_plan: str = None, safety_notes: str = None) -> bool:
        """
        Update the workout plan in Airtable.
        
        Args:
            goal: New goal (optional)
            generated_plan: New generated plan (optional)
            safety_notes: New safety notes (optional)
            
        Returns:
            bool: True if update successful, False otherwise
        """
        # Check if Airtable is properly configured
        if self.is_airtable_configured():
            try:
                table = self.get_airtable()
                fields = {}
                
                if goal is not None:
                    fields['goal'] = goal
                    self.goal = goal
                    
                if generated_plan is not None:
                    if isinstance(generated_plan, dict):
                        generated_plan = json.dumps(generated_plan)
                    fields['generated_plan'] = generated_plan
                    self.generated_plan = generated_plan
                    
                if safety_notes is not None:
                    fields['safety_notes'] = safety_notes
                    self.safety_notes = safety_notes
                
                if fields:
                    table.update(self.id, fields)
                    print(f"✅ WorkoutPlan {self.id} updated successfully in Airtable")
                    return True
                return True  # No changes to make
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Error updating workout plan {self.id} in Airtable: {error_msg}")
                
                # Provide specific guidance for common errors
                if "INVALID_VALUE_FOR_COLUMN" in error_msg:
                    print("💡 TIP: This error usually means a field is configured as 'Link to another record' in Airtable,")
                    print("   but you're trying to save text to it. Check that your field types are correct.")
                elif "INVALID_PERMISSIONS_OR_MODEL_NOT_FOUND" in error_msg:
                    print("💡 TIP: Check that your API key has 'data.records:read' and 'data.records:write' scopes.")
                
                return False
        else:
            print("⚠️ Airtable not configured, cannot update in Airtable")
            return False

    def delete(self) -> bool:
        """
        Delete the workout plan from Airtable.
        
        Returns:
            bool: True if deletion successful, False otherwise
        """
        # Check if Airtable is properly configured
        if self.is_airtable_configured():
            try:
                table = self.get_airtable()
                table.delete(self.id)
                print(f"✅ WorkoutPlan {self.id} deleted successfully from Airtable")
                return True
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Error deleting workout plan {self.id} from Airtable: {error_msg}")
                
                # Provide specific guidance for common errors
                if "INVALID_VALUE_FOR_COLUMN" in error_msg:
                    print("💡 TIP: This error usually means a field is configured as 'Link to another record' in Airtable,")
                    print("   but you're trying to save text to it. Check that your field types are correct.")
                elif "INVALID_PERMISSIONS_OR_MODEL_NOT_FOUND" in error_msg:
                    print("💡 TIP: Check that your API key has 'data.records:read' and 'data.records:write' scopes.")
                
                return False
        else:
            print("⚠️ Airtable not configured, cannot delete from Airtable")
            return False

    # ADD THIS STATIC DELETE METHOD
    @classmethod
    def delete(cls, plan_id: str) -> bool:
        """
        Delete a workout plan by ID (static method for Flask endpoint).
        
        Args:
            plan_id: The ID of the plan to delete
            
        Returns:
            bool: True if deletion successful, False otherwise
        """
        # Check if Airtable is properly configured
        if cls.is_airtable_configured():
            try:
                table = cls.get_airtable()
                table.delete(plan_id)
                print(f"✅ WorkoutPlan {plan_id} deleted successfully from Airtable")
                return True
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Error deleting workout plan {plan_id} from Airtable: {error_msg}")
                
                # Provide specific guidance for common errors
                if "INVALID_VALUE_FOR_COLUMN" in error_msg:
                    print("💡 TIP: This error usually means a field is configured as 'Link to another record' in Airtable,")
                    print("   but you're trying to save text to it. Check that your field types are correct.")
                elif "INVALID_PERMISSIONS_OR_MODEL_NOT_FOUND" in error_msg:
                    print("💡 TIP: Check that your API key has 'data.records:read' and 'data.records:write' scopes.")
                elif "NOT_FOUND" in error_msg:
                    print(f"💡 Workout plan {plan_id} not found in Airtable")
                
                return False
        else:
            print("⚠️ Airtable not configured, cannot delete from Airtable")
            return False