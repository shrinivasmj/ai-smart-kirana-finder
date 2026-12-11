# AI Smart Kirana Finder

A Flask, Leaflet and OpenStreetMap application for finding nearby grocery
shops through Geoapify Places, drawing routes with OSRM, and asking a
Groq-powered assistant about the current search results.

## Features

- Browser geolocation with manual coordinate fallback
- Nearby grocery search through the Geoapify Places API
- Haversine distance calculation and nearest-first sorting
- Leaflet map with synchronized shop markers and list selection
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
   key too if you want to use the chatbot:

   ```env
   GEOAPIFY_API_KEY=your_geoapify_key
   GROQ_API_KEY=your_key
   GROQ_MODEL=openai/gpt-oss-20b
   ```

3. Start the application:

   ```bash
   python app.py
   ```

4. Open `http://127.0.0.1:5000`.

## API endpoints

- `GET /api/health`
- `POST /api/shops/nearby`
- `POST /api/route`
- `POST /api/chat`

## Data and privacy

Search results are kept in temporary browser/request state and are not stored
in a database. Precise locations are sent only to the services needed for
search and routing. Nearby-shop search uses Geoapify Places; route requests
use OSRM. The Groq chat request receives shop names, categories, distances
and available details, not the user's coordinates.
