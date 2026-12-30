# TaskFlow — Day 12 Full-Stack Web App

TaskFlow is a responsive task management application built with Python Flask, SQLite, HTML, CSS and JavaScript.

## Features
- User registration and login with securely hashed passwords
- Personal task data stored in SQLite
- Create tasks with description, priority and due date
- Edit task title and description
- Change task status (Pending, In Progress, Completed)
- Delete tasks and filter by status
- REST API endpoints returning JSON
- Responsive interface for mobile and desktop

## Run locally
1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the app: `python app.py`
5. Open `http://127.0.0.1:5000`

## REST API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | API health check |
| GET | /api/tasks | List signed-in user's tasks |
| POST | /api/tasks | Create a task |
| PATCH | /api/tasks/{id} | Update task fields/status |
| DELETE | /api/tasks/{id} | Delete a task |

Task endpoints require a logged-in session. POST accepts JSON with title, description, priority and due_date. PATCH accepts fields such as title, description, priority, status and due_date.

## Deploy on Render
This repository includes `render.yaml` and `Procfile`. In Render, create a new Blueprint from this GitHub repository and follow the prompts. For persistent SQLite data, configure a persistent disk and set `DATABASE_PATH` to a file on that disk. The free web service may sleep when idle.

## Project structure
- `app.py` — Flask routes, authentication, SQLite and REST API
- `templates/` — landing, authentication and dashboard pages
- `static/` — responsive styling and task interactions

**Security note:** Set a strong `SECRET_KEY` environment variable before production use. This is an educational assignment project; add CSRF protection, rate limiting and stronger deployment/database configuration before handling real user data.


## One-click deployment

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://dashboard.render.com/blueprint/new?repo=https://github.com/NaeemGMulla/Day12-TaskFlow-Full-Stack)

Connect your GitHub account to Render, review the Blueprint settings, and click **Deploy Blueprint**. Render will provide the live `.onrender.com` URL after the service finishes deploying.
