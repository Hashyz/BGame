import streamlit as st
import pandas as pd
from db_helper import get_db_connection

st.set_page_config(
    page_title="User Management",
    page_icon="👥",
    layout="wide"
)

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Add User", "Edit User", "Delete User"])

db = get_db_connection()

if db is None:
    st.error("MongoDB connection not configured. Please add MONGODB_URI to your secrets.")
    st.info("Go to Secrets tab and add: MONGODB_URI = your_mongodb_connection_string")
    st.stop()

if page == "Dashboard":
    st.title("User Dashboard")
    
    if st.button("Refresh Data"):
        st.cache_resource.clear()
        st.rerun()
    
    users = db.get_all_users()
    
    if users:
        st.success(f"Total Users: {len(users)}")
        
        search = st.text_input("Search by User ID", "")
        if search:
            users = [u for u in users if search.lower() in str(u.get('User_ID', '')).lower()]
        
        if users:
            df = pd.DataFrame(users)
            if '_id' in df.columns:
                df = df.drop('_id', axis=1)
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("No users match your search.")
    else:
        st.info("No users found in the database.")

elif page == "Add User":
    st.title("Add New User")
    
    with st.form("add_user_form"):
        user_id = st.text_input("User ID *", help="Required field")
        proxy = st.text_input("Proxy", help="Format: ip:port:username:password")
        email = st.text_input("Email")
        
        col1, col2 = st.columns(2)
        with col1:
            custom_field_name = st.text_input("Custom Field Name")
        with col2:
            custom_field_value = st.text_input("Custom Field Value")
        
        submitted = st.form_submit_button("Add User", type="primary")
        
        if submitted:
            if not user_id:
                st.error("User ID is required")
            else:
                user_data = {"User_ID": user_id}
                if proxy:
                    user_data["Proxy"] = proxy
                if email:
                    user_data["Email"] = email
                if custom_field_name and custom_field_value:
                    user_data[custom_field_name] = custom_field_value
                
                success, message = db.insert_user(user_data)
                if success:
                    st.success(message)
                else:
                    st.error(message)

elif page == "Edit User":
    st.title("Edit User")
    
    user_id = st.text_input("Enter User ID to edit")
    
    if user_id:
        user = db.get_user_by_id(user_id)
        
        if user:
            st.success(f"User found: {user_id}")
            
            with st.form("edit_user_form"):
                st.subheader("Update Fields")
                
                editable_fields = {k: v for k, v in user.items() if k not in ['_id', 'User_ID']}
                
                updated_data = {}
                for field, value in editable_fields.items():
                    new_value = st.text_input(field, value=str(value) if value else "")
                    updated_data[field] = new_value
                
                st.divider()
                st.subheader("Add New Field")
                col1, col2 = st.columns(2)
                with col1:
                    new_field_name = st.text_input("New Field Name")
                with col2:
                    new_field_value = st.text_input("New Field Value")
                
                submitted = st.form_submit_button("Update User", type="primary")
                
                if submitted:
                    if new_field_name and new_field_value:
                        updated_data[new_field_name] = new_field_value
                    
                    if updated_data:
                        success, message = db.update_user(user_id, updated_data)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)
                    else:
                        st.warning("No changes to update")
        else:
            st.warning(f"User {user_id} not found")

elif page == "Delete User":
    st.title("Delete User")
    
    st.warning("This action cannot be undone!")
    
    user_id = st.text_input("Enter User ID to delete")
    
    if user_id:
        user = db.get_user_by_id(user_id)
        
        if user:
            st.info(f"User found: {user_id}")
            
            with st.expander("View User Details"):
                for key, value in user.items():
                    if key != '_id':
                        st.write(f"**{key}:** {value}")
            
            confirm = st.checkbox("I confirm I want to delete this user")
            
            if st.button("Delete User", type="primary", disabled=not confirm):
                success, message = db.delete_user(user_id)
                if success:
                    st.success(message)
                else:
                    st.error(message)
        else:
            st.warning(f"User {user_id} not found")

st.sidebar.divider()
st.sidebar.caption("User Management System v1.0")
