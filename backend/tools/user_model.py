import os
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from airtable import Airtable
from datetime import datetime

class User(UserMixin):
    def __init__(self, user_id, email, password_hash, name, fitness_level, equipment, goals, created_date, last_login):
        self.id = user_id
        self.email = email
        self.password_hash = password_hash
        self.name = name
        self.fitness_level = fitness_level
        self.equipment = equipment
        self.goals = goals
        self.created_date = created_date
        self.last_login = last_login

    @staticmethod
    def get_airtable():
        api_key = os.getenv('AIRTABLE_API_KEY')
        base_id = os.getenv('AIRTABLE_BASE_ID')
        return Airtable(base_id, 'Users', api_key)

    @classmethod
    def get_by_email(cls, email):
        table = cls.get_airtable()
        records = table.search('email', email)
        if records:
            fields = records[0]['fields']
            return cls(
                user_id=records[0]['id'],
                email=fields.get('email'),
                password_hash=fields.get('password_hash'),
                name=fields.get('name'),
                fitness_level=fields.get('fitness_level'),
                equipment=fields.get('equipment'),
                goals=fields.get('goals'),
                created_date=fields.get('created_date'),
                last_login=fields.get('last_login')
            )
        return None

    @classmethod
    def get_by_id(cls, user_id):
        table = cls.get_airtable()
        record = table.get(user_id)
        if record:
            fields = record['fields']
            return cls(
                user_id=record['id'],
                email=fields.get('email'),
                password_hash=fields.get('password_hash'),
                name=fields.get('name'),
                fitness_level=fields.get('fitness_level'),
                equipment=fields.get('equipment'),
                goals=fields.get('goals'),
                created_date=fields.get('created_date'),
                last_login=fields.get('last_login')
            )
        return None

    @classmethod
    def create(cls, email, password, name, fitness_level, equipment, goals):
        table = cls.get_airtable()
        password_hash = generate_password_hash(password)
        now = datetime.utcnow().isoformat()
        fields = {
            'email': email,
            'password_hash': password_hash,
            'name': name,
            'fitness_level': fitness_level,
            'equipment': equipment,
            'goals': goals,
            'created_date': now,
            'last_login': now
        }
        try:
            print('Attempting to insert user into Airtable:', {k: v for k, v in fields.items() if k != 'password_hash'})
            record = table.insert(fields)
            print('Airtable insert response:', record)
            return cls(
                user_id=record['id'],
                email=email,
                password_hash=password_hash,
                name=name,
                fitness_level=fitness_level,
                equipment=equipment,
                goals=goals,
                created_date=now,
                last_login=now
            )
        except Exception as e:
            print('Airtable insert error:', str(e))
            raise

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def update_profile(self, name, fitness_level, equipment, goals):
        """Update user profile and return success status"""
        try:
            print(f"🔄 Starting profile update for user {self.id}")
            print(f"📝 Update data - Name: {name}, Fitness: {fitness_level}, Equipment: {equipment}, Goals: {goals}")
            
            table = self.get_airtable()
            fields = {
                'name': name,
                'fitness_level': fitness_level,
                'equipment': equipment,
                'goals': goals
            }
            
            print(f"📤 Sending to Airtable: {fields}")
            
            # Perform the update - this should return the updated record
            updated_record = table.update(self.id, fields)
            print(f"✅ Airtable update response: {updated_record}")
            
            # Update the local object
            self.name = name
            self.fitness_level = fitness_level
            self.equipment = equipment
            self.goals = goals
            
            print("🎉 Profile update completed successfully")
            return True  # Make sure this returns True
            
        except Exception as e:
            print(f"❌ Profile update failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

    def update_last_login(self):
        """Update last login timestamp"""
        try:
            table = self.get_airtable()
            now = datetime.utcnow().isoformat()
            table.update(self.id, {'last_login': now})
            self.last_login = now
            return True
        except Exception as e:
            print(f"❌ Last login update error: {str(e)}")
            return False
