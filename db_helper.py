import certifi
from pymongo import MongoClient
import streamlit as st

ca = certifi.where()

class MongoDB:
    def __init__(self, connection_string):
        self.connection_string = connection_string
        self.client = None
        self.db = None
        self.collection = None
        
    def connect(self):
        try:
            self.client = MongoClient(self.connection_string, tlsCAFile=ca)
            if self.client.admin.command('ping')["ok"] == 1:
                self.db = self.client["Bspin"]
                self.collection = self.db["Users"]
                return True
            return False
        except Exception as e:
            st.error(f"Connection error: {e}")
            return False
    
    def get_all_users(self):
        try:
            users = list(self.collection.find({}))
            for user in users:
                user['_id'] = str(user['_id'])
            return users
        except Exception as e:
            st.error(f"Error fetching users: {e}")
            return []
    
    def get_user_by_id(self, user_id):
        try:
            user = self.collection.find_one({"User_ID": user_id})
            if user:
                user['_id'] = str(user['_id'])
            return user
        except Exception as e:
            st.error(f"Error fetching user: {e}")
            return None
    
    def insert_user(self, user_data):
        try:
            user_id = user_data.get('User_ID')
            if self.collection.count_documents({"User_ID": user_id}) == 0:
                self.collection.insert_one(user_data)
                return True, f"User {user_id} inserted successfully"
            else:
                return False, f"User {user_id} already exists"
        except Exception as e:
            return False, f"Error inserting user: {e}"
    
    def update_user(self, user_id, update_data):
        try:
            result = self.collection.update_one(
                {"User_ID": user_id},
                {"$set": update_data}
            )
            if result.modified_count == 1:
                return True, f"User {user_id} updated successfully"
            elif result.matched_count == 0:
                return False, f"User {user_id} not found"
            else:
                return True, f"No changes made to User {user_id}"
        except Exception as e:
            return False, f"Error updating user: {e}"
    
    def delete_user(self, user_id):
        try:
            result = self.collection.delete_one({"User_ID": user_id})
            if result.deleted_count == 1:
                return True, f"User {user_id} deleted successfully"
            else:
                return False, f"User {user_id} not found"
        except Exception as e:
            return False, f"Error deleting user: {e}"

@st.cache_resource
def get_db_connection():
    connection_string = st.secrets.get("MONGODB_URI", "")
    if not connection_string:
        return None
    db = MongoDB(connection_string)
    if db.connect():
        return db
    return None
