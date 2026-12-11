import html
import json
import math
import os
import tomllib
from collections.abc import Mapping
from pathlib import Path

import folium
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError
from streamlit_folium import st_folium
from streamlit_geolocation import streamlit_geolocation

from routes.chat_routes import (
    SYSTEM_PROMPT,
    apply_deterministic_filter,
    compact_shops,
)
from services.auth_service import (
    authenticate_user,
    create_user,
    init_auth_database,
)
from services.geoapify_service import GeoapifyError, search_grocery_places
from services.groq_service import GroqServiceError, chat_completion
from services.osrm_service import RouteError, get_route
from utils.shop_processor import process_geoapify_features


ROOT = Path(__file__).resolve().parent
AUTH_DATABASE = ROOT / "instance" / "users.sqlite3"
WELCOME_MESSAGE = (
    "Hi, I'm Sahana. Ask me to find the closest shop, compare results, "
    "or explain route details."
)


def load_runtime_settings():
    try:
        secrets = dict(st.secrets)
    except StreamlitSecretNotFoundError:
        secrets = {}

    general_secrets = secrets.pop("general", {})
    if isinstance(general_secrets, Mapping):
        secrets.update(general_secrets)

    for key, value in secrets.items():
        if isinstance(value, (str, int, float)):
            os.environ.setdefault(key, str(value))

    env_path = ROOT / ".env"
    if env_path.exists():
        with env_path.open("rb") as env_file:
            settings = tomllib.load(env_file)
        for key, value in settings.items():
            if not isinstance(value, str):
                raise TypeError(f"Expected a string value for {key} in .env")
            os.environ.setdefault(key, value)


def normalize_browser_location(value):
    if not isinstance(value, dict):
        return None

    coordinates = value.get("coords", value)
    if not isinstance(coordinates, dict):
        return None

    try:
        latitude = float(coordinates["latitude"])
        longitude = float(coordinates["longitude"])
    except (KeyError, TypeError, ValueError):
        return None

    if not math.isfinite(latitude) or not math.isfinite(longitude):
        return None
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        return None
    return {"latitude": latitude, "longitude": longitude}


def validate_search_radius(radius, maximum):
    try:
        numeric_radius = float(radius)
        maximum_radius = int(maximum)
    except (TypeError, ValueError):
        raise ValueError("Search radius must be a whole number of metres")

    if not math.isfinite(numeric_radius) or not numeric_radius.is_integer():
        raise ValueError("Search radius must be a whole number of metres")

    radius_m = int(numeric_radius)
    if not 100 <= radius_m <= maximum_radius:
        raise ValueError(
            f"Search radius must be between 100 and {maximum_radius} metres"
        )
    return radius_m


def shop_key(shop):
    return str(shop.get("shop_id") or f"{shop.get('osm_type')}:{shop.get('osm_id')}")


def format_distance(metres):
    if metres >= 1000:
        return f"{metres / 1000:.1f} km"
    return f"{round(metres)} m"


def make_map(location, shops, selected_id, route, radius):
    center = (
        [location["latitude"], location["longitude"]]
        if location
        else [20.5937, 78.9629]
    )
    zoom = 14 if location else 5
    map_view = folium.Map(location=center, zoom_start=zoom, control_scale=True)

    if location:
        folium.Marker(
            center,
            tooltip="Your location",
            popup="Your current location",
            icon=folium.Icon(color="blue", icon="user", prefix="fa"),
        ).add_to(map_view)
        folium.Circle(
            center,
            radius=radius,
            color="#2563EB",
            fill=True,
            fill_opacity=0.05,
        ).add_to(map_view)

    for shop in shops:
        name = shop.get("name") or "Unnamed shop"
        address = shop.get("address") or "Address not available"
        popup = (
            f"<strong>{html.escape(name)}</strong><br>"
            f"{html.escape(format_distance(shop['distance_m']))} away<br>"
            f"{html.escape(address)}"
        )
        selected = shop_key(shop) == selected_id
        folium.Marker(
            [shop["latitude"], shop["longitude"]],
            tooltip=name,
            popup=folium.Popup(popup, max_width=300),
            icon=folium.Icon(
                color="red" if selected else "green",
                icon="shopping-cart",
                prefix="fa",
            ),
        ).add_to(map_view)

    if route:
        folium.GeoJson(
            route["geometry"],
            name="Driving route",
            style_function=lambda _feature: {
                "color": "#2563EB",
                "weight": 5,
                "opacity": 0.9,
            },
        ).add_to(map_view)

    return map_view


def handle_map_click(map_state, shops):
    if not isinstance(map_state, dict):
        return
    clicked = map_state.get("last_object_clicked")
    if not isinstance(clicked, dict):
        return
    try:
        latitude = float(clicked["lat"])
        longitude = float(clicked["lng"])
    except (KeyError, TypeError, ValueError):
        return

    for shop in shops:
        if (
            math.isclose(latitude, shop["latitude"], abs_tol=0.00001)
            and math.isclose(longitude, shop["longitude"], abs_tol=0.00001)
        ):
            key = shop_key(shop)
            if st.session_state.get("selected_shop_id") != key:
                st.session_state.selected_shop_id = key
                st.rerun()
            return


def set_authenticated_user(user):
    st.session_state.user_id = user["id"]
    st.session_state.user_name = user["name"]
    st.session_state.user_email = user["email"]
    st.session_state.demo_mode = False


def render_authentication():
    st.title("AI Smart Kirana Finder")
    st.write(
        "Discover nearby grocery and Kirana shops, compare distances, "
        "view routes, and ask Sahana about your results."
    )
    demo_tab, login_tab, signup_tab = st.tabs(
        ["Try demo", "Log in", "Create account"]
    )

    with demo_tab:
        st.subheader("Explore without an account")
        st.caption("You can use browser location or enter coordinates manually.")
        if st.button("Continue as demo", type="primary"):
            st.session_state.demo_mode = True
            st.session_state.user_name = "Demo Explorer"
            st.rerun()

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email address", key="login_email")
            password = st.text_input(
                "Password", type="password", key="login_password"
            )
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            user = authenticate_user(AUTH_DATABASE, email, password)
            if user:
                set_authenticated_user(user)
                st.rerun()
            st.error("Incorrect email or password.")

    with signup_tab:
        with st.form("signup_form"):
            name = st.text_input("Full name", key="signup_name")
            email = st.text_input("Email address", key="signup_email")
            password = st.text_input(
                "Password", type="password", key="signup_password"
            )
            confirm_password = st.text_input(
                "Confirm password", type="password", key="signup_confirm_password"
            )
            submitted = st.form_submit_button("Create account", type="primary")
        if submitted:
            if len(name.strip()) < 2:
                st.error("Please enter your full name.")
            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")
            elif len(password) < 8:
                st.error("Password must be at least 8 characters.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            else:
                user_id = create_user(AUTH_DATABASE, name, email, password)
                if user_id is None:
                    st.error("An account with this email already exists.")
                else:
                    set_authenticated_user(
                        {
                            "id": user_id,
                            "name": name.strip(),
                            "email": email.strip().lower(),
                        }
                    )
                    st.rerun()


def render_sidebar(config):
    with st.sidebar:
        st.header("Find nearby shops")

        location_result = streamlit_geolocation()
        browser_location = normalize_browser_location(location_result)
        if browser_location and browser_location != st.session_state.get(
            "last_browser_location"
        ):
            st.session_state.last_browser_location = browser_location
            st.session_state.location = browser_location

        location = st.session_state.get("location")
        if location:
            st.caption(
                f"Location: {location['latitude']:.5f}, "
                f"{location['longitude']:.5f}"
            )
        else:
            st.info("Request browser location or enter coordinates below.")

        with st.expander("Enter coordinates manually"):
            latitude_text = st.text_input("Latitude", key="manual_latitude")
            longitude_text = st.text_input("Longitude", key="manual_longitude")
            if st.button("Use this location"):
                manual_location = normalize_browser_location(
                    {
                        "latitude": latitude_text,
                        "longitude": longitude_text,
                    }
                )
                if manual_location is None:
                    st.error("Enter valid latitude and longitude coordinates.")
                else:
                    st.session_state.location = manual_location
                    st.rerun()

        maximum_radius = int(config.MAX_RADIUS_M)
        if maximum_radius < 100:
            raise ValueError("MAX_RADIUS_M must be at least 100 metres")
        standard_radii = [500, 1000, 1500, 3000, 5000, 10000]
        radius_options = [
            radius for radius in standard_radii if radius <= maximum_radius
        ]
        if not radius_options:
            radius_options = [maximum_radius]
        default_radius = min(
            radius_options,
            key=lambda radius: abs(radius - int(config.DEFAULT_RADIUS_M)),
        )
        radius_options.append("Custom")
        radius_choice = st.selectbox(
            "Search radius",
            radius_options,
            index=radius_options.index(default_radius),
            format_func=lambda value: (
                "Custom distance" if value == "Custom" else format_distance(value)
            ),
        )
        custom_radius = None
        if radius_choice == "Custom":
            custom_radius = st.number_input(
                "Custom radius (metres)",
                min_value=100,
                max_value=maximum_radius,
                value=min(default_radius, maximum_radius),
                step=100,
            )

        category = st.selectbox(
            "Shop category",
            ["all", "convenience", "supermarket", "grocery", "general"],
            format_func=lambda value: (
                "All categories" if value == "all" else value.title()
            ),
        )
        search_clicked = st.button(
            "Find Nearby Kirana Shops", type="primary", use_container_width=True
        )
        if st.button("Log out", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    selected_radius = (
        custom_radius if radius_choice == "Custom" else radius_choice
    )
    return search_clicked, selected_radius, category


def render_shop_list(shops, selected_id, location, config):
    st.subheader("Nearby shops")
    if not st.session_state.shops:
        st.info("Search to see nearby mapped shops.")
        return
    if not shops:
        st.info("No shops match this category. Try another category.")
        return

    st.caption(f"{len(shops)} mapped shop(s) found. Map data may be incomplete.")
    for index, shop in enumerate(shops):
        key = shop_key(shop)
        with st.container(border=True):
            st.markdown(
                f"**{shop.get('name') or 'Unnamed shop'}**"
                f" · {format_distance(shop['distance_m'])} approx."
            )
            st.caption(
                f"{shop.get('category', 'grocery').title()} · "
                f"{shop.get('address') or 'Address not available'}"
            )
            if shop.get("opening_hours"):
                st.caption(f"Opening hours: {shop['opening_hours']}")
            if shop.get("phone"):
                st.caption(f"Phone: {shop['phone']}")
            select_column, route_column = st.columns(2)
            if select_column.button(
                "View on map",
                key=f"select-shop-{index}-{key}",
                use_container_width=True,
            ):
                st.session_state.selected_shop_id = key
                st.rerun()
            if route_column.button(
                "Get route",
                key=f"route-shop-{index}-{key}",
                use_container_width=True,
            ):
                st.session_state.selected_shop_id = key
                try:
                    st.session_state.route = get_route(
                        location["latitude"],
                        location["longitude"],
                        shop["latitude"],
                        shop["longitude"],
                        config.OSRM_URL,
                        config.REQUEST_TIMEOUT,
                    )
                    st.session_state.route_error = None
                except RouteError as exc:
                    st.session_state.route = None
                    st.session_state.route_error = str(exc)
                st.rerun()


def answer_chat(message, config):
    shops = compact_shops(st.session_state.shops)
    shops = apply_deterministic_filter(message, shops)
    route = st.session_state.get("route")
    route_context = None
    if route:
        route_context = {
            "distance_m": route["distance_m"],
            "duration_s": route["duration_s"],
        }
    context = {
        "shops": shops,
        "selected_shop_id": st.session_state.get("selected_shop_id"),
        "route": route_context,
    }
    return chat_completion(
        config.GROQ_API_KEY,
        config.GROQ_MODEL,
        SYSTEM_PROMPT,
        json.dumps(context, ensure_ascii=False),
        message.strip()[:500],
    )


def render_chat(config):
    st.subheader("Ask Sahana")
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt_columns = st.columns(2)
    quick_prompt = None
    if prompt_columns[0].button("Which shop is closest?"):
        quick_prompt = "Which shop is closest?"
    if prompt_columns[1].button("Which shops are within 500 metres?"):
        quick_prompt = "Which shops are within 500 metres?"

    typed_prompt = st.chat_input(
        "Ask about the nearby shops…", max_chars=500
    )
    message = quick_prompt or typed_prompt
    if message:
        st.session_state.chat_messages.append(
            {"role": "user", "content": message}
        )
        try:
            with st.spinner("Sahana is thinking…"):
                answer = answer_chat(message, config)
        except GroqServiceError as exc:
            answer = f"AI unavailable: {exc}"
        st.session_state.chat_messages.append(
            {"role": "assistant", "content": answer}
        )
        st.rerun()

    if st.button("Clear conversation"):
        st.session_state.chat_messages = [
            {"role": "assistant", "content": WELCOME_MESSAGE}
        ]
        st.rerun()


def render_dashboard(config):
    st.session_state.setdefault("location", None)
    st.session_state.setdefault("last_browser_location", None)
    st.session_state.setdefault("shops", [])
    st.session_state.setdefault("selected_shop_id", None)
    st.session_state.setdefault("route", None)
    st.session_state.setdefault("route_error", None)
    st.session_state.setdefault(
        "chat_messages",
        [{"role": "assistant", "content": WELCOME_MESSAGE}],
    )

    search_clicked, radius_value, category = render_sidebar(config)
    if search_clicked:
        location = st.session_state.get("location")
        if not location:
            st.error("Set your location before searching.")
        else:
            st.session_state.shops = []
            st.session_state.selected_shop_id = None
            st.session_state.route = None
            st.session_state.route_error = None
            try:
                radius = validate_search_radius(
                    radius_value, config.MAX_RADIUS_M
                )
                with st.spinner("Searching mapped grocery shops…"):
                    features = search_grocery_places(
                        location["latitude"],
                        location["longitude"],
                        radius,
                        config.GEOAPIFY_API_KEY,
                        config.GEOAPIFY_URL,
                        config.REQUEST_TIMEOUT,
                    )
                st.session_state.shops = process_geoapify_features(
                    features, location["latitude"], location["longitude"]
                )
                st.session_state.selected_shop_id = None
                st.session_state.route = None
                st.session_state.route_error = None
            except ValueError as exc:
                st.error(str(exc))
            except GeoapifyError as exc:
                st.error(str(exc))

    st.title("AI Smart Kirana Finder")
    st.caption(
        f"Welcome, {st.session_state.get('user_name', 'Explorer')}. "
        "Discover local grocery shops, compare distances, and plan a route."
    )

    visible_shops = [
        shop
        for shop in st.session_state.shops
        if category == "all" or shop.get("category") == category
    ]
    results_column, map_column = st.columns([0.9, 1.1])
    with results_column:
        render_shop_list(
            visible_shops,
            st.session_state.selected_shop_id,
            st.session_state.get("location"),
            config,
        )
    with map_column:
        st.subheader("Map")
        map_view = make_map(
            st.session_state.get("location"),
            visible_shops,
            st.session_state.selected_shop_id,
            st.session_state.get("route"),
            int(radius_value),
        )
        map_state = st_folium(
            map_view, width=700, height=500, key="kirana-finder-map"
        )
        handle_map_click(map_state, visible_shops)
        if st.session_state.route_error:
            st.error(st.session_state.route_error)
        elif st.session_state.route:
            route = st.session_state.route
            st.success(
                f"Route: {format_distance(route['distance_m'])} driving distance, "
                f"about {max(1, round(route['duration_s'] / 60))} min. "
                "This is not live traffic."
            )

    render_chat(config)


def main():
    st.set_page_config(
        page_title="AI Smart Kirana Finder",
        page_icon="🛒",
        layout="wide",
    )
    load_runtime_settings()
    from config import Config

    init_auth_database(AUTH_DATABASE)
    if not (
        st.session_state.get("user_id")
        or st.session_state.get("demo_mode")
    ):
        render_authentication()
        return

    render_dashboard(Config)


if __name__ == "__main__":
    main()
