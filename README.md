# 🎬 CineMatch AI

### AI-Powered Personalized Movie Recommendation System

CineMatch AI is a personalized movie recommendation web application that helps users discover movies based on their genre preferences, preferred genre ratings, minimum movie rating, and runtime constraints.

It uses real-time movie data from **The Movie Database (TMDB) API** and a weighted utility-based recommendation algorithm to rank movies according to user preferences.

---

## ✨ Features

- **Personalized Recommendations:** Get movie recommendations based on selected genres.
- **Genre Preferences:** Select multiple genres and assign preference ratings from 1 to 5.
- **Minimum Rating Filter:** Filter movies using their TMDB ratings.
- **Runtime Filter:** Set a maximum movie runtime.
- **Movie Search:** Search for movies by title.
- **Movie Details:** Explore movie information, director, and cast.
- **Explainable Recommendations:** View recommendation scores, score breakdowns, and reasons behind recommendations.
- **Real Movie Data:** Fetch movie information dynamically using the TMDB API.
- **Responsive Interface:** Explore movies through a modern, dark-themed React interface.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| React.js | Frontend UI |
| JavaScript | Frontend logic |
| CSS | Styling and responsive design |
| Python | Backend logic |
| FastAPI | REST API development |
| TMDB API | Movie data source |
| Requests | HTTP communication with TMDB |
| Uvicorn | Backend development server |

**Database:** MongoDB is planned for future user data persistence; it is not currently implemented.

## 🏗️ System Architecture

```text
              USER
                |
                v
       React Frontend (Vite)
                |
                | HTTP Requests
                v
         FastAPI Backend
                |
         +------+------+
         |             |
         v             v
     TMDB API    Recommendation
         |          Engine
         |             |
         +------+------+
                |
                v
       Ranked Recommendations
                |
                v
          React Frontend
                |
                v
          USER INTERFACE
```

## 🧠 Recommendation Algorithm

CineMatch AI uses a **weighted utility-based scoring algorithm** to rank movies.

It considers four major factors:

| Factor | Weight |
|---|---:|
| Genre Preference Score | 40% |
| TMDB Rating Score | 35% |
| Popularity Score | 15% |
| Recency Score | 10% |

### Scoring Formula

When genre preferences are selected:

```text
Final Score =
    (Genre Score × 0.40) +
    (Rating Score × 0.35) +
    (Popularity Score × 0.15) +
    (Recency Score × 0.10)
```

### How It Works

1. **Genre Score:** Measures how closely a movie matches the user's selected genres and their preference ratings.
2. **Rating Score:** Converts the TMDB rating into a 0–100 scale.
3. **Popularity Score:** Normalizes movie popularity relative to the filtered candidate movies.
4. **Recency Score:** Gives higher scores to relatively recent releases.

Movies are filtered according to the user's constraints and then sorted by their final recommendation scores in descending order.

The recommendation engine is currently rule-based and utility-driven; it does not use a trained machine learning model.

## 📂 Project Structure

```text
CineMatch-AI/
│
├── agent/
│   ├── __init__.py
│   ├── preferences.py
│   ├── recommender.py
│   └── utility.py
│
├── backend/
│   ├── app/
│   │   ├── services/
│   │   │   ├── recommender.py
│   │   │   └── tmdb.py
│   │   └── main.py
│   └── test_tmdb.py
│
├── data/
│   └── movies.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── main.py
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git
- TMDB API Read Access Token

### 1. Clone the Repository

```bash
git clone https://github.com/abhinav25005229-creator/CineMatch-AI.git

cd CineMatch-AI
```

### 2. Configure Backend

Create and activate a virtual environment:

**Windows PowerShell:**

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install fastapi uvicorn requests python-dotenv httpx
```

Create a `.env` file inside the `backend/` directory:

```env
TMDB_BEARER_TOKEN=your_tmdb_read_access_token
```

Replace the placeholder with your own TMDB API Read Access Token.

### 3. Start the Backend

From the project root:

```powershell
cd backend

uvicorn app.main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 4. Configure Frontend

Open another terminal:

```powershell
cd frontend

npm install
```

### 5. Start the Frontend

```powershell
npm run dev
```

Open the local URL displayed by Vite, usually:

`http://localhost:5173`

Your frontend and backend should now be running.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend status |
| GET | `/api/movies/popular` | Fetch popular movies |
| GET | `/api/movies/search` | Search movies |
| GET | `/api/genres` | Fetch movie genres |
| GET | `/api/movies/{id}` | Get movie details |
| GET | `/api/movies/{id}/credits` | Get cast and crew |
| GET | `/api/recommendations` | Generate recommendations |
| GET | `/api/movies/{id}/similar` | Fetch similar movies |

## 🔐 Environment Variables

The project requires a TMDB API Read Access Token.

Keep your token inside `backend/.env`.

**Never commit API tokens, passwords, or secret credentials to GitHub.**

The `.env` file is excluded through `.gitignore`.

## 🚀 Future Improvements

- User authentication and individual profiles.
- MongoDB integration for storing preferences and watchlists.
- Machine learning-based recommendation models.
- Collaborative filtering using user ratings and behavior.
- Movie recommendation based on mood and viewing history.
- Improved caching and API performance.
- Deployment with cloud hosting.
- User feedback and recommendation improvements.

## ⚠️ Current Limitations

- Recommendations currently use a limited page of TMDB popular movies.
- User preferences are not persistently stored.
- The recommendation engine uses weighted rules rather than a trained ML model.
- Runtime filtering may require additional TMDB detail requests.

## 🙋 Author

**Abhinav Kumar**

B.Tech – Computer Science and Information Technology

GitHub: [@abhinav25005229-creator](https://github.com/abhinav25005229-creator)

Project Repository: [CineMatch AI](https://github.com/abhinav25005229-creator/CineMatch-AI)

## 📜 Disclaimer

This product uses the TMDB API but is not endorsed or certified by TMDB.

Movie information, ratings, and images are provided by TMDB.

---

⭐ If you find this project interesting, consider giving the repository a star!
