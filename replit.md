# User Management System

## Overview
A Streamlit-based web application for managing users stored in MongoDB and running automated game sessions. This app provides a clean UI for user management and game automation.

## Project Structure
- `main.py` - Main Streamlit application with all pages
- `db_helper.py` - MongoDB connection and database operations helper module
- `game_utils.py` - Game automation utilities (proxy, datetime, API calls)
- `.streamlit/config.toml` - Streamlit server configuration

## Features
- **Dashboard**: View all users in a searchable table
- **Add User**: Create new user records with custom fields
- **Edit User**: Update existing user data or add new fields
- **Delete User**: Remove users with confirmation
- **Config**: Set game configuration (ScoreRangeMin/Max, delays)
- **Play Game**: Run automated game sessions for users

## Game Automation
The game automation:
1. Submits score to Unity Leaderboards API
2. Sends run_started analytics event
3. Sends run_ended analytics event with score and duration
4. Uses configurable random delays for safety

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
- 2025-12-17: Added Config and Play Game pages for game automation
- 2025-12-17: Initial setup of Streamlit user management app
