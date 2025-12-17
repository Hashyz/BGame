import os
import streamlit as st
import pandas as pd
from datetime import datetime
from db_helper import get_db_connection
from game_utils import run_game, extract_session_id, test_proxy

st.set_page_config(
    page_title="User Management",
    page_icon="👥",
    layout="wide"
)

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

if not ADMIN_PASSWORD:
    st.error("ADMIN_PASSWORD not configured!")
    st.info("Go to Secrets tab and add: ADMIN_PASSWORD = your_secure_password")
    st.stop()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("Login")
    st.markdown("---")
    
    password = st.text_input("Enter Password", type="password")
    
    if st.button("Login", type="primary"):
        if password == ADMIN_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password")
    
    st.stop()

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Add User", "Edit User", "Delete User", "Config", "Play Game", "History", "Proxy Tester"])

if st.sidebar.button("Logout"):
    st.session_state.authenticated = False
    st.rerun()

db = get_db_connection()

if db is None:
    st.error("MongoDB connection not configured. Please add MONGODB_URI to your secrets.")
    st.info("Go to Secrets tab and add: MONGODB_URI = your_mongodb_connection_string")
    st.stop()

if "config" not in st.session_state:
    st.session_state.config = {
        "score_min": 2100,
        "score_max": 3500,
        "delay_min": 3,
        "delay_max": 10
    }

if page == "Dashboard":
    st.title("User Dashboard")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Refresh Data"):
            st.cache_resource.clear()
            st.rerun()
    
    users = db.get_all_users()
    
    if users:
        st.success(f"Total Users: {len(users)}")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            search = st.text_input("Search by User ID", "")
        with col2:
            show_password = st.checkbox("Show Passwords", value=False)
        
        if search:
            users = [u for u in users if search.lower() in str(u.get('User_ID', '')).lower()]
        
        if users:
            df = pd.DataFrame(users)
            if '_id' in df.columns:
                df = df.drop('_id', axis=1)
            
            if 'Password' in df.columns and not show_password:
                df['Password'] = '••••••••'
            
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

elif page == "Config":
    st.title("Game Configuration")
    
    st.subheader("Score Settings")
    col1, col2 = st.columns(2)
    with col1:
        score_min = st.number_input("Score Range Min", min_value=0, max_value=10000, 
                                     value=st.session_state.config["score_min"])
    with col2:
        score_max = st.number_input("Score Range Max", min_value=0, max_value=10000,
                                     value=st.session_state.config["score_max"])
    
    st.subheader("Delay Settings (Safety)")
    st.info("Random delay between actions to avoid detection")
    col1, col2 = st.columns(2)
    with col1:
        delay_min = st.number_input("Min Delay (seconds)", min_value=1, max_value=60,
                                     value=st.session_state.config["delay_min"])
    with col2:
        delay_max = st.number_input("Max Delay (seconds)", min_value=1, max_value=120,
                                     value=st.session_state.config["delay_max"])
    
    if st.button("Save Configuration", type="primary"):
        if score_min > score_max:
            st.error("Score Min cannot be greater than Score Max")
        elif delay_min > delay_max:
            st.error("Delay Min cannot be greater than Delay Max")
        else:
            st.session_state.config = {
                "score_min": score_min,
                "score_max": score_max,
                "delay_min": delay_min,
                "delay_max": delay_max
            }
            st.success("Configuration saved!")
    
    st.divider()
    st.subheader("Current Configuration")
    st.json(st.session_state.config)

elif page == "Play Game":
    st.title("Play Game")
    
    st.subheader("Current Config")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Score Min", st.session_state.config["score_min"])
    col2.metric("Score Max", st.session_state.config["score_max"])
    col3.metric("Delay Min", f"{st.session_state.config['delay_min']}s")
    col4.metric("Delay Max", f"{st.session_state.config['delay_max']}s")
    
    st.divider()
    
    users = db.get_all_users()
    user_ids = [u.get("User_ID", "") for u in users if u.get("User_ID")]
    
    if not user_ids:
        st.warning("No users found. Please add users first.")
        st.stop()
    
    selected_user_id = st.selectbox("Select User", user_ids)
    
    if selected_user_id:
        user_data = db.get_user_by_id(selected_user_id)
        
        if user_data:
            with st.expander("User Details"):
                st.write(f"**Player ID:** {user_data.get('Player_ID', 'N/A')}")
                st.write(f"**In-Game User ID:** {user_data.get('inGameUser_id', 'N/A')}")
                proxy_val = user_data.get('Proxy', 'N/A')
                if proxy_val and proxy_val != 'N/A':
                    masked_proxy = proxy_val[:8] + '*' * (len(proxy_val) - 12) + proxy_val[-4:] if len(proxy_val) > 12 else '****'
                    st.write(f"**Proxy:** {masked_proxy}")
                else:
                    st.write("**Proxy:** N/A")
            
            st.divider()
            
            authorization = st.text_input("Authorization Token (Bearer)", 
                                           help="The in-game cookies token",
                                           type="password")
            
            session_input = st.text_input("Analytics Session ID", 
                                          help="Can be a plain string or JSON with sessionID",
                                          type="password")
            
            if st.button("Run Game", type="primary"):
                if not authorization:
                    st.error("Authorization token is required")
                elif not session_input:
                    st.error("Session ID is required")
                else:
                    session_id = extract_session_id(session_input)
                    
                    if not session_id:
                        st.error("Could not extract session ID from input")
                    else:
                        st.info(f"Using Session ID: {session_id}")
                        
                        log_container = st.empty()
                        logs = []
                        
                        def log_callback(msg):
                            logs.append(msg)
                            log_container.code("\n".join(logs))
                        
                        with st.spinner("Running game..."):
                            success, final_logs = run_game(
                                user_data=user_data,
                                authorization=authorization,
                                session_id=session_id,
                                score_min=st.session_state.config["score_min"],
                                score_max=st.session_state.config["score_max"],
                                delay_min=st.session_state.config["delay_min"],
                                delay_max=st.session_state.config["delay_max"],
                                log_callback=log_callback
                            )
                        
                        score_from_logs = None
                        for log in final_logs:
                            if "Generated random score:" in log:
                                try:
                                    score_from_logs = int(log.split(":")[-1].strip())
                                except:
                                    pass
                        
                        log_entry = {
                            "timestamp": datetime.now(),
                            "user_id": selected_user_id,
                            "success": success,
                            "score": score_from_logs,
                            "logs": final_logs
                        }
                        db.add_game_log(log_entry)
                        
                        if success:
                            st.success("Game completed successfully!")
                        else:
                            st.error("Game failed. Check logs above.")

elif page == "History":
    st.title("Game History")
    
    col1, col2 = st.columns([4, 1])
    with col1:
        limit = st.selectbox("Show last", [25, 50, 100, 200], index=0)
    with col2:
        if st.button("Clear All Logs"):
            if db.clear_game_logs():
                st.success("Logs cleared!")
                st.rerun()
    
    logs = db.get_game_logs(limit=limit)
    
    if logs:
        st.success(f"Showing {len(logs)} records")
        
        for log in logs:
            status = "Success" if log.get("success") else "Failed"
            status_color = "green" if log.get("success") else "red"
            timestamp = log.get("timestamp", "Unknown")
            user_id = log.get("user_id", "Unknown")
            score = log.get("score", "N/A")
            
            with st.expander(f"[{timestamp}] {user_id} - Score: {score} - :{status_color}[{status}]"):
                detailed_logs = log.get("logs", [])
                if detailed_logs:
                    st.code("\n".join(detailed_logs))
                else:
                    st.info("No detailed logs available")
    else:
        st.info("No game history found. Run some games first!")

elif page == "Proxy Tester":
    st.title("Proxy Tester")
    
    st.info("Test if proxies are working before running games")
    
    tab1, tab2 = st.tabs(["Test Single Proxy", "Test All User Proxies"])
    
    with tab1:
        proxy_input = st.text_input("Proxy String", placeholder="ip:port:username:password")
        
        if st.button("Test Proxy", type="primary"):
            if not proxy_input:
                st.error("Please enter a proxy string")
            else:
                with st.spinner("Testing proxy..."):
                    success, message, elapsed = test_proxy(proxy_input)
                
                if success:
                    st.success(f"{message} - Response time: {elapsed}s")
                else:
                    st.error(message)
    
    with tab2:
        users = db.get_all_users()
        users_with_proxy = [u for u in users if u.get("Proxy")]
        
        st.write(f"Found {len(users_with_proxy)} users with proxies")
        
        if st.button("Test All Proxies", type="primary"):
            if not users_with_proxy:
                st.warning("No users with proxies found")
            else:
                results = []
                progress = st.progress(0)
                status_text = st.empty()
                
                for i, user in enumerate(users_with_proxy):
                    user_id = user.get("User_ID", "Unknown")
                    proxy = user.get("Proxy", "")
                    
                    status_text.text(f"Testing {user_id}...")
                    success, message, elapsed = test_proxy(proxy, timeout=15)
                    
                    results.append({
                        "User_ID": user_id,
                        "Proxy": proxy[:30] + "..." if len(proxy) > 30 else proxy,
                        "Status": "Working" if success else "Failed",
                        "Details": message,
                        "Response Time": f"{elapsed}s" if elapsed else "N/A"
                    })
                    
                    progress.progress((i + 1) / len(users_with_proxy))
                
                status_text.empty()
                progress.empty()
                
                df = pd.DataFrame(results)
                
                working = len([r for r in results if r["Status"] == "Working"])
                failed = len(results) - working
                
                col1, col2 = st.columns(2)
                col1.metric("Working", working, delta_color="normal")
                col2.metric("Failed", failed, delta_color="inverse")
                
                st.dataframe(df, use_container_width=True)

st.sidebar.divider()
st.sidebar.caption("User Management System v3.0")
