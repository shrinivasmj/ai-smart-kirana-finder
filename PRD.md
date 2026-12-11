# Product Requirements Document (PRD)

# AI Smart Kirana Finder

**Document version:** 1.0\
**Project type:** Python-based web application / academic mini project\
**Status:** Development planning\
**Primary LLM provider:** Groq API\
**Database:** Not required for the initial version

------------------------------------------------------------------------

## 1. Product Overview

### 1.1 Product name

**AI Smart Kirana Finder**

### 1.2 Product summary

AI Smart Kirana Finder is a location-based web application that helps
users discover nearby small grocery stores (Kirana shops), view their
information on an interactive map, compare distances, and navigate to a
selected shop using a suggested route.

The application uses the browser's Geolocation API to obtain the user's
current location (with permission), OpenStreetMap data queried through
the Overpass API to identify nearby grocery shops, OpenStreetMap-based
map tiles for map display, and the OSRM routing service to calculate
routes. A conversational AI assistant powered by a Groq-hosted large
language model helps users search for shops using natural-language
requests and understand the available results.

### 1.3 Problem statement

People may find it difficult to identify small grocery or Kirana shops
near their current location, especially when they are unfamiliar with an
area. General map searches may not make it easy to focus on small local
grocery stores or compare nearby options.

This project aims to provide one simple interface where users can: -
Find nearby grocery and Kirana shops. - See shop locations on a map. -
Understand each shop's available OpenStreetMap information. - Compare
approximate distances. - Select a shop and view a route. - Ask an AI
assistant to help interpret or filter search results.

### 1.4 Product vision

Make it easier for users to discover nearby local grocery shops and
reach a selected shop through a simple map-based experience with an AI
assistant.

------------------------------------------------------------------------

## 2. Goals and Success Criteria

### 2.1 Main goals

1.  Detect the user's current location after permission is granted.
2.  Search for nearby grocery shops using OpenStreetMap data.
3.  Display relevant shop results with names and available details.
4.  Calculate approximate straight-line distance from the user to each
    shop.
5.  Display the user and shops on an interactive map.
6.  Allow the user to select a shop.
7.  Request a route from OSRM and display it on the map.
8.  Provide an AI chatbot using the Groq API.
9.  Support natural-language shop search and questions about the current
    results.
10. Work without a persistent application database in the initial
    release.

### 2.2 Success criteria

The project is considered successful when: - A user can grant location
permission and see their position. - The application can retrieve nearby
grocery-related OpenStreetMap objects when data is available. - Results
are shown as both a list and map markers. - Distances are calculated and
displayed consistently. - Selecting a result requests and displays a
route when OSRM can find one. - The chatbot can answer questions using
the shop data supplied by the application. - API failures and missing
data are communicated clearly. - No database is required to run the core
application.

### 2.3 Out of scope for the first release

-   Shop owner accounts or shop registration.
-   User login and account management.
-   Online ordering, payments, delivery or inventory management.
-   Live stock availability and product prices.
-   User reviews and ratings.
-   Guaranteed opening hours or phone numbers.
-   Persistent user profiles, search history or a shop database.
-   Guaranteed coverage of every Kirana shop in a region.

------------------------------------------------------------------------

## 3. Target Users and Use Cases

### 3.1 Target users

-   Residents looking for nearby small grocery shops.
-   Visitors who are unfamiliar with a locality.
-   Students or workers who need to find a nearby shop.
-   Users who prefer asking a chatbot rather than applying map filters
    manually.

### 3.2 Primary use cases

  -----------------------------------------------------------------------
  ID                      Use case                Expected result
  ----------------------- ----------------------- -----------------------
  UC-01                   Open the website        Application loads and
                                                  explains location
                                                  access

  UC-02                   Allow location access   User coordinates are
                                                  obtained

  UC-03                   Search nearby shops     Nearby grocery-related
                                                  map objects are
                                                  retrieved

  UC-04                   View shop details       Available name,
                                                  category, address and
                                                  coordinates are shown

  UC-05                   Compare distance        Shops can be understood
                                                  by distance from the
                                                  user

  UC-06                   View map                User and shop markers
                                                  appear on the map

  UC-07                   Select a shop           Selected shop is
                                                  highlighted

  UC-08                   Get directions          Route is requested and
                                                  drawn on the map

  UC-09                   Ask the AI assistant    AI responds using the
                                                  current search context

  UC-10                   Search in natural       AI helps interpret the
                          language                request and the
                                                  application filters
                                                  available results
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 4. Core User Journey and Project Flow

The following is the required end-to-end flow.

### Step 1: User opens website

-   Display the application name and a short explanation.
-   Show a clear **Find Nearby Kirana Shops** action.
-   Explain that location permission is needed to search nearby.
-   Do not request location without a user action or clear browser
    permission flow.

### Step 2: Current location detection

-   Use the browser Geolocation API through JavaScript.
-   Request permission from the user.
-   Obtain latitude and longitude.
-   Send the coordinates to the Python backend.
-   Show a loading state while location is being acquired.

**Important:** Browser geolocation is a browser API, not a Python API.
In a Python web application, a small amount of frontend JavaScript is
needed to access it. The browser normally requires HTTPS, except for
localhost development.

### Step 3: Nearby grocery shop search

-   The backend receives the user's coordinates and search radius.
-   Query the Overpass API for relevant OpenStreetMap elements.
-   Search suitable tags, such as:
    -   `shop=convenience`
    -   `shop=supermarket`
    -   `shop=general`
    -   `shop=grocery` where present in the source data
-   Use a configurable radius, with a sensible default such as 1,500
    metres.
-   Allow the user to retry or expand the radius if few results are
    found.

**Data limitation:** Overpass can only return objects mapped in
OpenStreetMap. Many small Kirana shops may not be mapped, may have
incomplete tags, or may be categorised differently. The application must
not imply that its results are a complete list of all shops.

### Step 4: Shop information processing

For each returned OpenStreetMap element: - Identify its element type and
OSM ID. - Extract its coordinates. - Extract the shop name, if
available. - Extract category and other useful tags. - Use available
address tags when present. - Normalise the data into a consistent
application format. - Remove duplicate or invalid results.

Possible fields:

  Field             Description
  ----------------- ---------------------------------
  `osm_type`        OSM node, way or relation
  `osm_id`          OpenStreetMap object identifier
  `name`            Shop name, if mapped
  `category`        Grocery-related category
  `latitude`        Shop latitude
  `longitude`       Shop longitude
  `address`         Available address information
  `opening_hours`   Opening-hours tag, if present
  `phone`           Phone tag, if present
  `distance_m`      Calculated distance from user

Do not invent missing names, addresses, opening hours or phone numbers.
Show "Not available" where appropriate.

### Step 5: Distance calculation

-   Calculate the approximate straight-line distance between the user
    and each shop.
-   Use the Haversine formula.
-   Sort results by distance by default.
-   Label this value as an approximate distance, not road travel
    distance.

The Haversine formula is:

``` text
a = sin²(Δlat / 2) + cos(lat1) × cos(lat2) × sin²(Δlon / 2)
c = 2 × atan2(√a, √(1 − a))
distance = R × c
```

Where: - Latitude and longitude are converted to radians. - `R` is the
Earth's mean radius, approximately 6,371,000 metres.

### Step 6: Display shops on map

-   Use Leaflet with OpenStreetMap map tiles.
-   Show the user's location with a distinct marker.
-   Show each shop with a marker.
-   Fit the map bounds to include the user and returned shops.
-   Clicking a marker should show a popup with the available shop
    information.
-   Keep the shop list and map selection synchronised.

### Step 7: Shop selection

-   Allow selection from either the result list or map marker.
-   Highlight the selected shop.
-   Show available details and its approximate distance.
-   Provide a **Get Route** action.

### Step 8: Route generation

-   Send the user's coordinates and selected shop coordinates to the
    Python backend.
-   Call the OSRM Route API using the driving profile by default.
-   Request route geometry and navigation steps where supported.
-   Handle cases where no route is returned.
-   Clearly distinguish straight-line distance from OSRM route distance.

Example endpoint pattern:

``` text
https://router.project-osrm.org/route/v1/driving/{longitude},{latitude};{longitude},{latitude}?overview=full&geometries=geojson&steps=true
```

OSRM coordinates must be supplied in **longitude,latitude** order.

### Step 9: Best route display

-   Draw the returned route geometry on the Leaflet map.
-   Show route distance and estimated duration supplied by OSRM.
-   Display the route from the user's current position to the selected
    shop.
-   Show a clear route error if the routing service cannot calculate a
    route.

**Meaning of "best route":** In the initial version, display the route
returned by OSRM for the selected routing profile. Do not claim it is
the best route across all transport modes or based on live traffic. The
public OSRM demo service has usage limits and is not a guaranteed
production service.

### Step 10: AI integration

-   Provide a chatbot interface powered by a Groq-hosted LLM.
-   Send the user's message and a compact representation of the current
    shop results to the backend.
-   Ask the model to answer using only the supplied shop data for
    factual claims about search results.
-   Support natural-language requests such as:
    -   "Show the closest grocery shop."
    -   "Which shop is within 500 metres?"
    -   "Find a convenience store."
    -   "Compare the first three shops."
    -   "How can I reach the selected shop?"
-   The application, not the LLM, performs authoritative distance
    calculations, filtering, and route requests.
-   The LLM can interpret requests and explain results, but it must not
    invent shops or routes.

------------------------------------------------------------------------

## 5. Functional Requirements

  -----------------------------------------------------------------------
  ID                      Requirement             Priority
  ----------------------- ----------------------- -----------------------
  FR-01                   The website shall       Must
                          provide a clear         
                          location-based search   
                          action.                 

  FR-02                   The frontend shall      Must
                          request location        
                          permission through      
                          browser geolocation.    

  FR-03                   The frontend shall send Must
                          valid coordinates to    
                          the backend.            

  FR-04                   The backend shall query Must
                          Overpass for            
                          grocery-related OSM     
                          objects.                

  FR-05                   The backend shall       Must
                          process and normalise   
                          returned shop data.     

  FR-06                   The backend shall       Must
                          calculate straight-line 
                          distances.              

  FR-07                   The application shall   Must
                          sort results by         
                          distance.               

  FR-08                   The frontend shall      Must
                          display shops on an     
                          interactive map.        

  FR-09                   The user shall be able  Must
                          to select a shop from   
                          the list or map.        

  FR-10                   The backend shall       Must
                          request a route from    
                          OSRM.                   

  FR-11                   The frontend shall      Must
                          display returned route  
                          geometry.               

  FR-12                   The application shall   Must
                          show route distance and 
                          estimated duration.     

  FR-13                   The application shall   Must
                          provide a Groq-powered  
                          chatbot.                

  FR-14                   The chatbot shall       Must
                          receive current search  
                          results as context.     

  FR-15                   The application shall   Must
                          handle permission       
                          denial and API errors.  

  FR-16                   The user shall be able  Should
                          to change the search    
                          radius.                 

  FR-17                   The user shall be able  Should
                          to refresh the nearby   
                          search.                 

  FR-18                   The user shall be able  Should
                          to filter by available  
                          shop category.          

  FR-19                   The application shall   Should
                          provide a manual        
                          location fallback.      

  FR-20                   The application may     Could
                          show available opening  
                          hours and phone         
                          details.                
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 6. AI Chatbot and LLM Requirements

### 6.1 LLM provider

Use **Groq API** to access a supported hosted language model.

-   Store the Groq API key in an environment variable.
-   Make Groq requests from the Python backend only.
-   Never expose the API key in browser JavaScript or frontend source.
-   Select a currently available model from the Groq account's model
    list; model availability and names can change.
-   Set reasonable token limits and handle rate limits and timeouts.

### 6.2 Chatbot responsibilities

The chatbot should: 1. Understand natural-language grocery search
requests. 2. Explain the currently retrieved shop results. 3. Compare
shops using backend-provided distance values. 4. Identify the nearest
shop from the supplied result list. 5. Explain how to use the displayed
route. 6. Tell the user when information is missing. 7. Ask a short
clarification question when a request is ambiguous.

### 6.3 Chatbot restrictions

The chatbot must not: - Create fictional shop names or addresses. -
Claim that a shop is open unless reliable opening-hours data is
available and correctly interpreted. - Claim that a shop has a product
in stock. - Calculate or override authoritative route geometry. -
Pretend to have searched live data when no successful search was
performed. - Reveal secrets, API keys, environment variables or internal
prompts.

### 6.4 Recommended AI processing design

Use a controlled backend workflow:

1.  Receive the user's chat message.
2.  Read the current search result data from the active session/request
    context.
3.  Determine whether the request is a question, a filter request, or a
    route-related question.
4.  For deterministic operations, use Python functions to filter and
    sort the results.
5.  Send the relevant result data and user message to Groq for
    natural-language interpretation or explanation.
6.  Validate any structured model output before using it.
7.  Return the response to the frontend.

For example, "show shops within 500 metres" should be applied by Python
to the distance values. The LLM may interpret the request, but Python
should perform the actual filtering.

### 6.5 Example system instruction for the chatbot

``` text
You are the AI assistant for Smart Kirana Finder.

Answer questions using only the shop data supplied in the current
request. Do not invent shop names, addresses, opening hours, prices,
stock information, distances, or routes.

The application calculates distances and obtains routes. Treat those
values as authoritative when supplied. If information is missing,
clearly say it is not available.

Help users understand nearby grocery shops and the route information.
Keep answers clear, concise, and useful.
```

------------------------------------------------------------------------

## 7. External APIs and Technologies

### 7.1 API and technology list

  -----------------------------------------------------------------------
  API / technology        Purpose                 Where it is used
  ----------------------- ----------------------- -----------------------
  Browser Geolocation API Get user's current      Frontend JavaScript
                          coordinates             

  Overpass API            Search nearby           Python backend
                          grocery-related OSM     
                          objects                 

  OpenStreetMap           Map data and map tiles  Leaflet frontend

  OSRM API                Calculate route         Python backend
                          geometry, distance and  
                          duration                

  Groq API                LLM-powered chatbot     Python backend

  Leaflet.js              Interactive map and     Frontend
                          markers                 

  Python                  Application logic and   Backend
                          API integration         

  Streamlit or Flask      Web application         Application layer
                          framework               
  -----------------------------------------------------------------------

### 7.2 Geolocation API

Purpose: - Obtain user latitude and longitude. - Request browser
permission. - Handle denied, unavailable and timed-out location
requests.

Typical browser call:

``` javascript
navigator.geolocation.getCurrentPosition(
  (position) => {
    const latitude = position.coords.latitude;
    const longitude = position.coords.longitude;
    // Send coordinates to the Python backend.
  },
  (error) => {
    // Display a helpful location error.
  },
  { enableHighAccuracy: true, timeout: 10000 }
);
```

### 7.3 Overpass API

Purpose: - Query OpenStreetMap for grocery-related shops near the
user. - Return mapped objects and their available tags.

Example Overpass QL query:

``` text
[out:json][timeout:25];
(
  node(around:1500, USER_LATITUDE, USER_LONGITUDE)["shop"~"^(convenience|supermarket|general|grocery)$"];
  way(around:1500, USER_LATITUDE, USER_LONGITUDE)["shop"~"^(convenience|supermarket|general|grocery)$"];
  relation(around:1500, USER_LATITUDE, USER_LONGITUDE)["shop"~"^(convenience|supermarket|general|grocery)$"];
);
out center tags;
```

Replace the coordinate placeholders with validated numeric values. For
ways and relations, use the returned center coordinate when a direct
coordinate is not available.

Possible public endpoint:

``` text
https://overpass-api.de/api/interpreter
```

The public service can be busy or rate-limited. Add timeouts, error
handling, and a retry policy with backoff. Avoid sending repeated
requests unnecessarily.

### 7.4 OpenStreetMap and Leaflet

Purpose: - Display an interactive map. - Show the user's position and
nearby shops. - Draw the OSRM route.

Example tile URL:

``` text
https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png
```

Show visible OpenStreetMap attribution. Follow the tile usage policy; do
not bulk-download or prefetch tiles.

### 7.5 OSRM API

Purpose: - Calculate a route from the user's coordinates to the selected
shop. - Return route geometry, distance, duration and optional
navigation steps.

Example:

``` text
https://router.project-osrm.org/route/v1/driving/USER_LON,USER_LAT;SHOP_LON,SHOP_LAT?overview=full&geometries=geojson&steps=true
```

Use longitude first and latitude second. The public demo server is
suitable for a prototype subject to its usage policy, not a guaranteed
high-availability production dependency.

### 7.6 Groq API

Purpose: - Power the AI assistant using a hosted LLM. - Interpret
natural-language queries. - Explain and compare the current shop
results.

Python package:

``` bash
pip install groq
```

Example backend usage (adapt to the currently supported model name):

``` python
import os
from groq import Groq

client = Groq(api_key=os.environ["GROQ_API_KEY"])

response = client.chat.completions.create(
    model=os.environ["GROQ_MODEL"],
    messages=[
        {
            "role": "system",
            "content": "You are a helpful Smart Kirana Finder assistant."
        },
        {
            "role": "user",
            "content": "Which listed shop is closest?"
        }
    ],
    temperature=0.2,
)

answer = response.choices[0].message.content
```

The example demonstrates the integration pattern. Configure `GROQ_MODEL`
with a model currently available to the project in the Groq console.

------------------------------------------------------------------------

## 8. Recommended System Architecture

### 8.1 High-level architecture

``` text
+-----------------------------+
|         User Browser        |
|                             |
|  HTML / CSS / JavaScript    |
|  Geolocation API            |
|  Leaflet + OSM Map Tiles    |
|  Shop List + Chat UI        |
+--------------+--------------+
               |
               | HTTP requests
               v
+-----------------------------+
|        Python Backend       |
|                             |
|  Input Validation           |
|  Location/Search Controller |
|  Shop Data Processing       |
|  Haversine Distance         |
|  Route Controller           |
|  AI Chat Controller         |
+------+-----------+----------+
       |           |
       |           |
       v           v
+-------------+  +-------------+
| Overpass    |  | OSRM        |
| API         |  | API         |
+-------------+  +-------------+
       |
       | Shop data
       v
+-----------------------------+
| Python Search / Result Data |
+-----------------------------+
               |
               v
+-----------------------------+
| Groq API                    |
| LLM Chat Completion         |
+-----------------------------+
```

### 8.2 Architecture principles

-   Keep API keys on the backend.
-   Keep deterministic calculations in Python.
-   Treat external map data as incomplete and potentially stale.
-   Keep frontend responsibilities focused on user interaction and
    display.
-   Avoid a persistent database in the initial release.
-   Use temporary in-memory or session state only where necessary.
-   Do not send more personal location data to the LLM than needed.

### 8.3 Suggested technology stack

  Layer                       Recommended technology
  --------------------------- ---------------------------------------------
  Programming language        Python
  Web framework               Flask, or Streamlit for a simpler prototype
  Frontend                    HTML, CSS, JavaScript
  Map                         Leaflet.js
  Map data and tiles          OpenStreetMap
  Nearby shop search          Overpass API
  Routing                     OSRM API
  LLM                         Groq API
  HTTP requests               `requests`
  Distance calculation        Python `math` or `geopy`
  Environment configuration   `python-dotenv`
  Data exchange               JSON

**Framework recommendation:** Flask is a good choice if the project
needs a custom website with JavaScript geolocation and Leaflet.
Streamlit can reduce frontend work for a quick demonstration, but
integrating a fully customised Leaflet map and browser geolocation may
require additional components.

------------------------------------------------------------------------

## 9. Application Modules

### Module 1: Location Manager

Responsibilities: - Request and receive browser location. - Validate
coordinates. - Provide a manual location fallback. - Handle permission
and timeout errors.

### Module 2: Nearby Shop Finder

Responsibilities: - Build Overpass queries. - Call the Overpass API. -
Parse returned nodes, ways and relations. - Extract grocery-related
objects. - Handle empty responses and API errors.

### Module 3: Shop Data Processor

Responsibilities: - Normalise shop information. - Remove duplicates. -
Handle missing tags. - Produce a consistent JSON response.

### Module 4: Distance Calculator

Responsibilities: - Calculate Haversine distance. - Attach distance to
each shop. - Sort shops by nearest distance. - Support distance-based
filtering.

### Module 5: Map Manager

Responsibilities: - Render the map. - Display user and shop markers. -
Show shop popups. - Synchronise selected shop with the result list. -
Draw and clear route geometry.

### Module 6: Route Manager

Responsibilities: - Validate origin and destination coordinates. - Call
OSRM. - Parse route geometry and summary values. - Return route details
to the frontend. - Handle route-not-found and service errors.

### Module 7: AI Chatbot

Responsibilities: - Accept natural-language questions. - Use current
search results as context. - Interpret filtering and comparison
requests. - Call Groq securely from the backend. - Return concise
answers grounded in available data.

### Module 8: User Interface

Responsibilities: - Present search controls and status messages. -
Display shop cards and map. - Provide route actions. - Provide chatbot
interaction. - Show loading, empty and error states.

------------------------------------------------------------------------

## 10. User Interface Requirements

### 10.1 Main page

The main page should contain: - Application title: **AI Smart Kirana
Finder**. - Short description. - Find Nearby Shops button. - Search
radius selector. - Location status. - Interactive map. - Nearby shop
results. - AI chatbot panel.

### 10.2 Shop result card

Each shop card should show available information: - Shop name, or
"Unnamed shop". - Category. - Approximate distance. - Address, if
mapped. - Opening hours, if mapped. - **View on Map** action. - **Get
Route** action.

Do not display fabricated ratings, availability, prices or opening
status.

### 10.3 Map

The map should show: - User marker. - Shop markers. - Selected shop
marker state. - Shop information popup. - Route line after successful
routing. - OpenStreetMap attribution.

### 10.4 Chatbot

The chatbot should contain: - Message history for the active page
session. - Text input. - Send button. - Loading indicator. - Clear error
message if Groq is unavailable. - Optional example prompts.

### 10.5 UI states

Design for the following states: - Initial / location not requested. -
Waiting for location. - Location permission denied. - Searching for
shops. - Shops found. - No shops found. - Overpass service
unavailable. - Shop selected. - Route loading. - Route found. - Route
unavailable. - AI response loading. - AI service unavailable.

------------------------------------------------------------------------

## 11. Backend API Design

The following are suggested internal Flask endpoints. They are
application endpoints, not third-party API keys.

  Method   Endpoint              Purpose
  -------- --------------------- ------------------------------------
  `GET`    `/`                   Load the website
  `POST`   `/api/shops/nearby`   Search shops around coordinates
  `POST`   `/api/route`          Get route to a selected shop
  `POST`   `/api/chat`           Send a message to the AI assistant
  `GET`    `/api/health`         Check application status

### 11.1 Nearby shop request

``` json
{
  "latitude": 12.9716,
  "longitude": 77.5946,
  "radius": 1500
}
```

Example response:

``` json
{
  "success": true,
  "count": 1,
  "shops": [
    {
      "osm_type": "node",
      "osm_id": 123456,
      "name": "Example Grocery",
      "category": "convenience",
      "latitude": 12.972,
      "longitude": 77.595,
      "address": null,
      "distance_m": 75
    }
  ]
}
```

The example shop is illustrative only, not a real search result.

### 11.2 Route request

``` json
{
  "origin": {
    "latitude": 12.9716,
    "longitude": 77.5946
  },
  "destination": {
    "latitude": 12.972,
    "longitude": 77.595
  }
}
```

Example response:

``` json
{
  "success": true,
  "distance_m": 250,
  "duration_s": 120,
  "geometry": {
    "type": "LineString",
    "coordinates": [
      [77.5946, 12.9716],
      [77.595, 12.972]
    ]
  }
}
```

Geometry values above are illustrative. Actual geometry must come from
OSRM.

### 11.3 Chat request

``` json
{
  "message": "Which shop is closest?",
  "shops": [
    {
      "name": "Example Grocery",
      "category": "convenience",
      "distance_m": 75
    }
  ],
  "selected_shop_id": null
}
```

The backend should validate and limit the supplied context rather than
trusting arbitrary client data. Prefer deriving the active result
context from server-side session state where practical.

------------------------------------------------------------------------

## 12. Data Management Without a Database

The first release does not require MySQL, PostgreSQL, MongoDB, SQLite or
another persistent database.

### 12.1 Data flow

1.  The browser obtains the user's coordinates.
2.  The backend queries Overpass.
3.  The backend processes the returned data.
4.  Python calculates distances.
5.  The result is returned to the frontend.
6.  The frontend displays the list and map markers.
7.  When a shop is selected, the backend requests a route from OSRM.
8.  The chatbot receives the relevant current result context when the
    user sends a message.

### 12.2 Temporary storage

Use: - Request-scoped Python variables for one-off processing. - Flask
session or a short-lived in-memory structure only if the application
needs to retain the active search context. - Browser state for current
UI selection and map state.

A restart may clear in-memory state. That is acceptable for the initial
prototype. Do not treat client-submitted shop data as trusted; validate
it before use.

### 12.3 Data retention

-   Do not persist precise location history.
-   Do not store chatbot conversations permanently in the initial
    version.
-   Do not log API keys or unnecessary personal location information.
-   Clear temporary data when it is no longer needed.

------------------------------------------------------------------------

## 13. Non-Functional Requirements

### 13.1 Performance

-   Show progress indicators during external API requests.
-   Use request timeouts.
-   Avoid unnecessary repeated Overpass queries.
-   Limit the search radius to a configured maximum.
-   Keep chatbot context concise.
-   Avoid blocking the interface while a route or AI response is
    loading.

### 13.2 Reliability

-   Handle API timeouts, HTTP errors and malformed JSON.
-   Provide retry options for temporary failures.
-   Do not display fabricated fallback results.
-   Keep the map usable if the chatbot service is unavailable.
-   Keep shop results visible if route generation fails.

### 13.3 Security

-   Store Groq credentials in environment variables.
-   Add `.env` to `.gitignore`.
-   Validate all incoming coordinates and radius values.
-   Restrict CORS if separate frontend and backend origins are used.
-   Apply sensible request limits to chatbot and search endpoints.
-   Never expose secrets in frontend code or error messages.

### 13.4 Usability and accessibility

-   Use readable text and clear labels.
-   Provide useful error messages.
-   Support keyboard navigation for core controls.
-   Use distinct markers and selected-shop states.
-   Do not rely only on colour to communicate status.
-   Make the layout usable on mobile and desktop.

### 13.5 Compatibility

-   Support modern browsers with Geolocation API support.
-   Use HTTPS when deployed.
-   Provide a manual coordinate or location fallback if geolocation is
    unavailable.

------------------------------------------------------------------------

## 14. Error Handling

  -----------------------------------------------------------------------
  Scenario                            Expected application behaviour
  ----------------------------------- -----------------------------------
  User denies location permission     Explain why location is needed and
                                      offer manual location entry

  Location timeout                    Offer retry

  Invalid coordinates                 Reject request and show validation
                                      error

  Overpass timeout                    Show service unavailable message
                                      and retry option

  No mapped shops found               Explain that no matching mapped
                                      shops were found in the selected
                                      radius

  Shop has no name                    Display "Unnamed shop"

  Missing address                     Display "Address not available"

  OSRM cannot find route              Explain that a route is unavailable

  Groq API key missing                Show backend configuration error
                                      without exposing secrets

  Groq rate limit                     Show temporary AI service
                                      unavailable message

  Invalid LLM response                Return a safe fallback response

  Network disconnected                Show connection error and allow
                                      retry
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 15. Privacy and Responsible Data Use

-   Ask for location permission before accessing location.
-   Explain that coordinates are used to search nearby shops and
    calculate routes.
-   Send only necessary coordinates to the services that need them.
-   Do not send the user's exact location to Groq for ordinary shop
    comparisons unless it is necessary; shop names and calculated
    distances are generally sufficient.
-   Avoid storing location history.
-   Provide a manual search option where practical.
-   Follow the terms and usage policies of OpenStreetMap, Overpass, OSRM
    and Groq.
-   Display OpenStreetMap attribution wherever map data or tiles are
    shown.

------------------------------------------------------------------------

## 16. Testing Requirements

### 16.1 Functional testing

-   Verify location permission flow.
-   Verify valid and invalid coordinates.
-   Verify Overpass query construction.
-   Verify node and way coordinate extraction.
-   Verify missing shop names and addresses.
-   Verify duplicate handling.
-   Verify Haversine calculations.
-   Verify nearest-first sorting.
-   Verify marker and list synchronisation.
-   Verify OSRM coordinate order.
-   Verify route rendering.
-   Verify chatbot grounding in supplied results.

### 16.2 Integration testing

-   Test the backend against Overpass.
-   Test route requests against OSRM.
-   Test Groq authentication and completion.
-   Test the complete flow from location detection to route display.
-   Test behaviour when each external service is unavailable.

### 16.3 Example test cases

  -----------------------------------------------------------------------
  Test ID                 Input / condition       Expected result
  ----------------------- ----------------------- -----------------------
  TC-01                   Valid browser location  Coordinates reach
                                                  backend

  TC-02                   Location permission     Helpful message appears
                          denied                  

  TC-03                   Valid Overpass response Shop list is returned

  TC-04                   Empty Overpass response Empty-state message
                                                  appears

  TC-05                   Shop missing a name     "Unnamed shop" is
                                                  displayed

  TC-06                   Two shops at different  Nearest shop appears
                          distances               first

  TC-07                   User selects a shop     Correct shop is
                                                  highlighted

  TC-08                   Valid OSRM route        Route is drawn on map
                          response                

  TC-09                   OSRM returns no route   Route error is
                                                  displayed

  TC-10                   User asks for nearest   AI explains the nearest
                          shop                    supplied result

  TC-11                   User asks about stock   AI says stock data is
                          availability            unavailable

  TC-12                   Groq key is missing     Safe configuration
                                                  error is shown
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 17. Suggested Project Folder Structure

A Flask-based implementation can use this structure:

``` text
AI-Smart-Kirana-Finder/
│
├── app.py
├── config.py
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
├── README.md
│
├── services/
│   ├── __init__.py
│   ├── overpass_service.py
│   ├── distance_service.py
│   ├── osrm_service.py
│   └── groq_service.py
│
├── routes/
│   ├── __init__.py
│   ├── shop_routes.py
│   ├── route_routes.py
│   └── chat_routes.py
│
├── utils/
│   ├── __init__.py
│   ├── validators.py
│   └── shop_processor.py
│
├── templates/
│   └── index.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        ├── app.js
        ├── map.js
        ├── location.js
        └── chatbot.js
```

This is a suggested structure. For a small prototype, modules can
initially be kept simpler and separated as the project grows.

------------------------------------------------------------------------

## 18. Environment Variables and API Credentials

Create a `.env` file in the project root:

``` env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=your_available_groq_model
```

Do not commit `.env` to GitHub.

Create `.env.example`:

``` env
GROQ_API_KEY=
GROQ_MODEL=
```

### API key requirements

  -----------------------------------------------------------------------
  Service                 API key required?       Notes
  ----------------------- ----------------------- -----------------------
  Browser Geolocation API No                      Requires user
                                                  permission and a secure
                                                  browser context

  Overpass API            Generally no            Public endpoints have
                                                  usage limits and
                                                  policies

  OpenStreetMap standard  No conventional API key Must follow tile usage
  map tiles                                       policy and attribution
                                                  requirements

  OSRM public demo        No conventional API key Public service has
                                                  usage limits and is not
                                                  guaranteed

  Groq API                Yes                     Create and protect a
                                                  Groq API key
  -----------------------------------------------------------------------

The project should keep endpoint URLs configurable so services can be
changed without rewriting application logic.

------------------------------------------------------------------------

## 19. Dependencies

Suggested initial `requirements.txt`:

``` text
Flask
requests
groq
python-dotenv
```

Optional packages:

``` text
geopy
Flask-Cors
```

Use the Python standard library for Haversine calculations if an
additional distance package is not needed. Leaflet is typically loaded
in the frontend using its official CSS and JavaScript assets.

Install dependencies:

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

## 20. Development Plan

### Phase 1: Project setup

-   Create the Python project.
-   Set up Flask.
-   Create the basic website.
-   Configure environment variables.

**Deliverable:** Website starts locally.

### Phase 2: Location detection

-   Implement browser geolocation.
-   Send coordinates to Flask.
-   Validate coordinates.

**Deliverable:** Current location is available to the backend.

### Phase 3: Nearby shop search

-   Integrate Overpass API.
-   Parse grocery-related OSM objects.
-   Normalise shop information.

**Deliverable:** Nearby shop data is returned.

### Phase 4: Distance calculation

-   Implement Haversine formula.
-   Calculate and sort shop distances.

**Deliverable:** Nearest shops appear first.

### Phase 5: Map integration

-   Add Leaflet and OpenStreetMap tiles.
-   Add user and shop markers.
-   Connect map selection to shop cards.

**Deliverable:** Shops are visible and selectable on the map.

### Phase 6: Route integration

-   Integrate OSRM.
-   Retrieve route geometry.
-   Draw route and display route distance and duration.

**Deliverable:** User can view a route to a selected shop.

### Phase 7: Groq chatbot

-   Configure Groq API.
-   Build the chat backend.
-   Pass current shop context.
-   Implement grounded responses and natural-language filtering.

**Deliverable:** AI assistant answers questions about current results.

### Phase 8: Testing and finalisation

-   Test the full workflow.
-   Handle API errors.
-   Improve responsive layout.
-   Write setup instructions and project documentation.

**Deliverable:** Demonstrable end-to-end mini project.

------------------------------------------------------------------------

## 21. Acceptance Criteria

The initial version is ready for demonstration when all of the following
are true:

-   [ ] The website loads successfully.
-   [ ] The user can request current location.
-   [ ] Permission denial is handled.
-   [ ] Nearby grocery-related shops are requested from Overpass.
-   [ ] Returned shop information is processed without inventing missing
    values.
-   [ ] Approximate distances are calculated and sorted.
-   [ ] User and shop markers appear on the map.
-   [ ] A user can select a shop.
-   [ ] OSRM route geometry is displayed for a successful request.
-   [ ] Route distance and estimated duration are shown.
-   [ ] The Groq chatbot can answer questions about the current results.
-   [ ] The chatbot does not invent shops, stock, opening status or
    routes.
-   [ ] API failures have understandable error states.
-   [ ] No persistent database is required.
-   [ ] API keys are kept out of frontend code and source control.

------------------------------------------------------------------------

## 22. Risks, Constraints and Mitigations

  -----------------------------------------------------------------------
  Risk / constraint       Impact                  Mitigation
  ----------------------- ----------------------- -----------------------
  Kirana shops are        Incomplete search       Explain map-data
  missing from OSM        results                 coverage; allow radius
                                                  changes and future data
                                                  contributions

  OSM tags are            Some grocery shops are  Support relevant shop
  inconsistent            not matched             tags and make tag
                                                  filters configurable

  Overpass service is     Search may fail or be   Timeouts, restrained
  busy                    slow                    retries and clear error
                                                  states

  Public OSRM service is  Route requests may fail Keep routing service
  limited                                         configurable; use a
                                                  compliant hosted or
                                                  self-managed service if
                                                  needed

  Browser location is     Nearby search cannot    Offer manual location
  denied                  use current coordinates entry

  Groq rate limits or     Chatbot may be          Configure model through
  model changes           unavailable             environment variables
                                                  and provide a non-AI
                                                  core experience

  LLM may hallucinate     Incorrect shop          Ground answers in
                          information             supplied results and
                                                  keep calculations in
                                                  Python

  Map tile usage          Map may be unavailable  Follow OSM tile policy
  restrictions            if misused              and use an appropriate
                                                  provider for production
                                                  scale
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 23. Future Enhancements

Possible future versions may include: - More precise shop category
filters. - Search by manually entered area or landmark. - Walking or
cycling routes where a suitable routing service supports them. - Better
multilingual chatbot support. - Voice input for shop search. -
User-submitted shop corrections. - Shop owner registration and verified
shop profiles. - Ratings and reviews from a trusted source. - Product
availability only when supplied by participating shops. - A dedicated
production routing and geocoding provider. - Optional database support
if the project later needs persistent user or shop data.

These features are not required for the first release.

------------------------------------------------------------------------

## 24. Final Product Definition

AI Smart Kirana Finder is a Python-based, location-aware grocery
discovery web application. It combines browser geolocation,
OpenStreetMap and Overpass shop data, Python distance calculations,
Leaflet map visualisation, OSRM routing, and a Groq-powered
conversational assistant.

The initial version focuses on a complete working journey:

**Open website → Detect location → Search nearby shops → Process shop
data → Calculate distances → Display map → Select shop → Generate route
→ Show route → Ask the AI assistant.**

The application does not require a persistent database for this version.
Its usefulness depends on the availability and completeness of
OpenStreetMap data and the availability and usage limits of the external
services it integrates with.

------------------------------------------------------------------------

## 25. Reference Documentation

Use the official documentation and service policies while implementing
the project:

-   Browser Geolocation API:
    https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API
-   Overpass API: https://wiki.openstreetmap.org/wiki/Overpass_API
-   Overpass QL:
    https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL
-   OpenStreetMap tile usage policy:
    https://operations.osmfoundation.org/policies/tiles/
-   Leaflet documentation: https://leafletjs.com/reference.html
-   OSRM API: https://project-osrm.org/docs/
-   Groq documentation: https://console.groq.com/docs
-   Flask documentation: https://flask.palletsprojects.com/

**End of document.**
