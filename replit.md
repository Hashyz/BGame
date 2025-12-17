# User Management System

## Overview
A Streamlit-based web application for managing users stored in MongoDB. This app provides a clean UI for viewing, adding, editing, and deleting user records.

## Project Structure
- `main.py` - Main Streamlit application with pages for Dashboard, Add User, Edit User, Delete User
- `db_helper.py` - MongoDB connection and database operations helper module
- `.streamlit/config.toml` - Streamlit server configuration

## Features
- **Dashboard**: View all users in a searchable table
- **Add User**: Create new user records with custom fields
- **Edit User**: Update existing user data or add new fields
- **Delete User**: Remove users with confirmation

## Database
- MongoDB Atlas cluster
- Database: `Bspin`
- Collection: `Users`

## Environment Variables
- `MONGODB_URI` - MongoDB connection string (stored as secret)

## Running the App
The app runs on port 5000 using Streamlit:
```bash
streamlit run main.py
```

## Recent Changes
- 2025-12-17: Initial setup of Streamlit user management app
