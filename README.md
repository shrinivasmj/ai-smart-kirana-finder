# AI Smart Kirana Finder


🚀 **Live Website:** [Open AI Smart Kirana Finder](https://ai-smart-kirana-finder-shrinivasmj.onrender.com/)


A Flask application for finding nearby grocery shops through Geoapify Places,
drawing routes with OSRM, and asking a Groq-powered assistant about the current
search results. The dashboard uses Leaflet.

## Features

- Browser geolocation with manual coordinate fallback
- Nearby grocery search through the Geoapify Places API
- Haversine distance calculation and nearest-first sorting
- Interactive shop map with Leaflet
- OSRM driving route geometry, distance and duration
- Grounded Groq chatbot for result explanations and deterministic filtering

## Setup

1. Create a virtual environment and install dependencies:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and add your Geoapify API key. Add a Groq API
   key too if you want to use the chatbot. The configuration file uses TOML
   syntax, with values kept as strings:

   ```toml
   GEOAPIFY_API_KEY = "your_geoapify_key"
   GROQ_API_KEY = "your_key"
   GROQ_MODEL = "openai/gpt-oss-20b"
   ```

3. Run the Flask application locally:

   ```bash
   python app.py
   ```

4. Open `http://localhost:5000/` and choose the demo or log in. The dashboard
   remains available at `http://localhost:5000/app`.

## API endpoints

- `GET /api/health`
- `POST /api/shops/nearby`
- `POST /api/route`
- `POST /api/chat`

## Data and privacy

Search results and precise locations are kept in temporary session state and
are not stored in the account database. Account details and password hashes
are stored in SQLite. Precise locations are sent only to the services needed
for search and routing. Nearby-shop search uses Geoapify Places; route requests
use OSRM. The Groq chat request receives shop names, categories, distances and
route summary details, not the user's coordinates.
