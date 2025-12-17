import os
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
        self._connect()
        
    def _connect(self):
        try:
            self.client = MongoClient(self.connection_string, tlsCAFile=ca)
            if self.client.admin.command('ping')["ok"] == 1:
                self.db = self.client["Bspin"]
                self.collection = self.db["Users"]
                self.logs_collection = self.db["GameLogs"]
                return True
            return False
        except Exception as e:
            st.error(f"Connection error: {e}")
            return False
    
    def _ensure_connected(self):
        if self.collection is None:
            self._connect()
        return self.collection is not None
    
    def get_all_users(self):
        if not self._ensure_connected():
            st.error("Database connection not available")
            return []
        try:
            users = list(self.collection.find({}))
            for user in users:
                user['_id'] = str(user['_id'])
            return users
        except Exception as e:
            st.error(f"Error fetching users: {e}")
            return []
    
    def get_user_by_id(self, user_id):
        if not self._ensure_connected():
            st.error("Database connection not available")
            return None
        try:
            user = self.collection.find_one({"User_ID": user_id})
            if user:
                user['_id'] = str(user['_id'])
            return user
        except Exception as e:
            st.error(f"Error fetching user: {e}")
            return None
    
    def insert_user(self, user_data):
        if not self._ensure_connected():
            return False, "Database connection not available"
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
        if not self._ensure_connected():
            return False, "Database connection not available"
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
        if not self._ensure_connected():
            return False, "Database connection not available"
        try:
            result = self.collection.delete_one({"User_ID": user_id})
            if result.deleted_count == 1:
                return True, f"User {user_id} deleted successfully"
            else:
                return False, f"User {user_id} not found"
        except Exception as e:
            return False, f"Error deleting user: {e}"
    
    def add_game_log(self, log_data):
        if not self._ensure_connected():
            return False
        try:
            self.logs_collection.insert_one(log_data)
            return True
        except Exception as e:
            return False
    
    def get_game_logs(self, limit=100):
        if not self._ensure_connected():
            return []
        try:
            logs = list(self.logs_collection.find({}).sort("timestamp", -1).limit(limit))
            for log in logs:
                log['_id'] = str(log['_id'])
            return logs
        except Exception as e:
            return []
    
    def clear_game_logs(self):
        if not self._ensure_connected():
            return False
        try:
            self.logs_collection.delete_many({})
            return True
        except Exception as e:
            return False

@st.cache_resource
def get_db_connection():
    connection_string = os.environ.get("MONGODB_URI", "")
    if not connection_string:
        return None
    db = MongoDB(connection_string)
    if db.collection is not None:
        return db
    return None
