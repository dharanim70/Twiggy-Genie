from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from pathlib import Path
from datetime import datetime, timedelta
import json
import secrets

from backend.database import SessionLocal
from backend.models import User, Cart, Order
from backend.auth import get_current_user

router = APIRouter(prefix="/api", tags=["Commerce"])

# Load dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"

with open(DATASET_DIR / "restaurants.json", "r", encoding="utf-8") as f:
    restaurants = json.load(f)

with open(DATASET_DIR / "dishes.json", "r", encoding="utf-8") as f:
    dishes = json.load(f)

confirmations = {}


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Normalize food types
def normalize_food_type(food_type):
    value = str(food_type or "").strip().lower()

    if value in ["veg", "vegetarian"]:
        return "veg"

    if value in ["egg", "eggetarian"]:
        return "egg"

    if value in ["nonveg", "non-veg", "non vegetarian", "non-vegetarian"]:
        return "nonveg"

    return value


# Check dietary and allergen restrictions
def check_dish_for_user(dish, user):
    diet = str(user.diet or "").strip().lower()
    food_type = normalize_food_type(dish.get("veg_type"))

    # Vegetarian users
    if diet == "veg" and food_type != "veg":
        return False

    # Jain users
    if diet == "jain":
        if food_type != "veg":
            return False

        if not dish.get("jain_friendly", False):
            return False

    # Eggetarian users can eat vegetarian and egg dishes
    if diet == "eggetarian":
        if food_type not in ["veg", "egg"]:
            return False

    # Non-vegetarian users can eat all supported food types
    if diet == "nonveg":
        pass

    # Unknown diet must be rejected safely
    if diet not in ["veg", "jain", "eggetarian", "nonveg"]:
        return False

    # Check allergens
    user_allergens = {
        item.strip().lower()
        for item in (user.allergens or "").split(",")
        if item.strip()
    }

    dish_allergens = {
        str(item).strip().lower()
        for item in dish.get("allergens", [])
    }

    if user_allergens.intersection(dish_allergens):
        return False

    return True


def get_dish(dish_id):
    return next(
        (dish for dish in dishes if dish.get("id") == dish_id),
        None
    )


# Check every cart item before checkout
def validate_cart_restrictions(db, user):
    cart_items = db.query(Cart).filter(
        Cart.user_id == user.id
    ).all()

    violations = []

    for item in cart_items:
        dish = get_dish(item.dish_id)

        if dish is None:
            violations.append(item.dish_id)
            continue

        if not check_dish_for_user(dish, user):
            violations.append(dish["name"])

    if violations:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Your cart contains food that violates your dietary or allergen restrictions.",
                "restricted_items": violations
            }
        )


def get_cart_details(db, user):
    cart_items = db.query(Cart).filter(
        Cart.user_id == user.id
    ).all()

    result = []
    total = 0

    for item in cart_items:
        dish = get_dish(item.dish_id)

        if dish is None:
            continue

        subtotal = dish["price"] * item.quantity
        total += subtotal

        result.append({
            "dish_id": dish["id"],
            "name": dish["name"],
            "quantity": item.quantity,
            "unit_price": dish["price"],
            "subtotal": subtotal
        })

    return result, total


class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    confirm_over_2000: bool = False


# 1. Search restaurants
@router.get("/restaurants")
def search_restaurants(
    city: str = None,
    cuisine: str = None,
    current_user: User = Depends(get_current_user)
):
    selected_city = city or current_user.city
    results = []

    for restaurant in restaurants:
        if restaurant["city"].lower() != selected_city.lower():
            continue

        if cuisine and cuisine.lower() not in restaurant["cuisine"].lower():
            continue

        results.append({
            "id": restaurant["id"],
            "name": restaurant["name"],
            "city": restaurant["city"],
            "cuisine": restaurant["cuisine"],
            "rating": restaurant["rating"],
            "is_open": restaurant["is_open"],
            "price_band": restaurant["price_band"]
        })

    return {
        "count": len(results),
        "restaurants": results
    }


# 2. Get restaurant menu
@router.get("/restaurants/{restaurant_id}/menu")
def get_restaurant_menu(
    restaurant_id: str,
    current_user: User = Depends(get_current_user)
):
    restaurant = next(
        (r for r in restaurants if r["id"] == restaurant_id),
        None
    )

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if restaurant["city"].lower() != current_user.city.lower():
        raise HTTPException(
            status_code=403,
            detail="Restaurant is outside your selected city"
        )

    menu = [
        dish for dish in dishes
        if dish["restaurant_id"] == restaurant_id
        and check_dish_for_user(dish, current_user)
    ]

    return {
        "restaurant": {
            "id": restaurant["id"],
            "name": restaurant["name"],
            "city": restaurant["city"],
            "cuisine": restaurant["cuisine"]
        },
        "count": len(menu),
        "menu": menu
    }


# 3. Add item to cart
@router.post("/cart/add")
def add_to_cart(
    request: AddToCartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    dish = get_dish(request.dish_id)

    if dish is None:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    if not check_dish_for_user(dish, current_user):
        raise HTTPException(
            status_code=400,
            detail="Dish violates your diet or allergen restrictions"
        )

    restaurant = next(
        (r for r in restaurants if r["id"] == dish["restaurant_id"]),
        None
    )

    if restaurant is None or restaurant["city"].lower() != current_user.city.lower():
        raise HTTPException(
            status_code=400,
            detail="Dish is not available in your selected city"
        )

    cart_item = db.query(Cart).filter(
        Cart.user_id == current_user.id,
        Cart.dish_id == request.dish_id
    ).first()

    if cart_item:
        cart_item.quantity += request.quantity
    else:
        db.add(Cart(
            user_id=current_user.id,
            dish_id=request.dish_id,
            quantity=request.quantity
        ))

    db.commit()

    return {
        "message": "Item added to cart",
        "dish": dish["name"],
        "quantity_added": request.quantity
    }


# 4. View cart
@router.get("/cart")
def view_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    items, total = get_cart_details(db, current_user)

    return {
        "items": items,
        "total_amount": total,
        "budget": current_user.budget,
        "within_budget": total <= current_user.budget
    }


# 5. Preview order
@router.post("/order/preview")
def preview_order(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Recheck dietary and allergen restrictions
    validate_cart_restrictions(db, current_user)

    items, total = get_cart_details(db, current_user)

    if not items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    confirmation_id = secrets.token_urlsafe(24)

    confirmations[confirmation_id] = {
        "user_id": current_user.id,
        "total": total,
        "expires_at": datetime.utcnow() + timedelta(minutes=10)
    }

    return {
        "confirmation_id": confirmation_id,
        "items": items,
        "total_amount": total,
        "budget": current_user.budget,
        "requires_budget_confirmation": total > 2000,
        "message": "Please confirm before placing the order",
        "expires_in_minutes": 10
    }


# 6. Place order
@router.post("/order/place")
def place_order(
    request: PlaceOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    confirmation = confirmations.get(request.confirmation_id)

    if confirmation is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid confirmation ID"
        )

    if confirmation["user_id"] != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Confirmation does not belong to you"
        )

    if confirmation["expires_at"] < datetime.utcnow():
        confirmations.pop(request.confirmation_id, None)

        raise HTTPException(
            status_code=400,
            detail="Confirmation expired"
        )

    # Recheck restrictions before final order placement
    validate_cart_restrictions(db, current_user)

    items, total = get_cart_details(db, current_user)

    if not items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    if total != confirmation["total"]:
        raise HTTPException(
            status_code=400,
            detail="Cart changed. Preview again"
        )

    if total > 2000 and not request.confirm_over_2000:
        raise HTTPException(
            status_code=400,
            detail="Explicit confirmation required"
        )

    order = Order(
        user_id=current_user.id,
        status="PLACED",
        total_amount=total
    )

    db.add(order)

    db.query(Cart).filter(
        Cart.user_id == current_user.id
    ).delete()

    db.commit()
    db.refresh(order)

    confirmations.pop(request.confirmation_id, None)

    return {
        "message": "Order placed successfully",
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount
    }


# 7. Track order
@router.get("/orders/{order_id}/track")
def track_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status not in ["CANCELLED", "DELIVERED"]:
        created = order.created_at.replace(tzinfo=None)
        elapsed = (datetime.utcnow() - created).total_seconds()

        if elapsed >= 120:
            order.status = "DELIVERED"
        elif elapsed >= 60:
            order.status = "OUT_FOR_DELIVERY"
        elif elapsed >= 30:
            order.status = "PREPARING"
        elif elapsed >= 15:
            order.status = "CONFIRMED"

        db.commit()

    return {
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount,
        "created_at": order.created_at
    }


# 8. Cancel order
@router.post("/orders/{order_id}/cancel")
def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status not in ["PLACED", "CONFIRMED"]:
        raise HTTPException(
            status_code=400,
            detail="Order cannot be cancelled at this stage"
        )

    order.status = "CANCELLED"
    db.commit()

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }