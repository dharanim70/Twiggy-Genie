
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import json

from backend.database import Base, engine
from backend import models
from backend.auth import router as auth_router
from backend.commerce import router as commerce_router

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI application
app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering platform",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(auth_router)
app.include_router(commerce_router)

# Dataset location
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"


# Load JSON dataset
def load_data(filename):
    file_path = DATASET_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


restaurants = load_data("restaurants.json")
dishes = load_data("dishes.json")


# Home API
@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie API",
        "status": "running"
    }


# Health check API
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "restaurants": len(restaurants),
        "dishes": len(dishes)
    }


# Basic restaurant listing API
@app.get("/restaurants")
def get_restaurants(
    city: str = None,
    cuisine: str = None
):
    results = restaurants

    if city:
        results = [
            r for r in results
            if r.get("city", "").lower() == city.lower()
        ]

    if cuisine:
        results = [
            r for r in results
            if cuisine.lower() in r.get("cuisine", "").lower()
        ]

    return {
        "count": len(results),
        "restaurants": results
    }


# Basic restaurant menu API
@app.get("/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id: str):

    restaurant = next(
        (
            r for r in restaurants
            if r.get("id") == restaurant_id
        ),
        None
    )

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    menu = [
        d for d in dishes
        if d.get("restaurant_id") == restaurant_id
    ]

    return {
        "restaurant": restaurant,
        "count": len(menu),
        "menu": menu
    }
