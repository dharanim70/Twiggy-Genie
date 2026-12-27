
import json
import time
import urllib.request
import urllib.error
from pathlib import Path
from statistics import mean

BASE_URL = "http://127.0.0.1:8000"
BASE_DIR = Path(__file__).resolve().parent

INTENTS_FILE = BASE_DIR / "dataset" / "intents.json"
DISHES_FILE = BASE_DIR / "dataset" / "dishes.json"

with open(INTENTS_FILE, "r", encoding="utf-8") as f:
    intents = json.load(f)


def api_request(method, endpoint, token=None, data=None):
    url = BASE_URL + endpoint
    headers = {"Content-Type": "application/json"}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = json.dumps(data).encode("utf-8") if data is not None else None

    request = urllib.request.Request(
        url, data=body, headers=headers, method=method
    )

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            return {
                "success": True,
                "status": response.status,
                "data": result,
                "latency": time.perf_counter() - start
            }

    except urllib.error.HTTPError as error:
        try:
            detail = json.loads(error.read().decode("utf-8"))
        except Exception:
            detail = str(error)

        return {
            "success": False,
            "status": error.code,
            "data": detail,
            "latency": time.perf_counter() - start
        }

    except Exception as error:
        return {
            "success": False,
            "status": 0,
            "data": str(error),
            "latency": time.perf_counter() - start
        }


def normalize_food_type(value):
    value = str(value or "").strip().lower()

    if value in ["veg", "vegetarian"]:
        return "veg"

    if value in ["egg", "eggetarian"]:
        return "egg"

    if value in ["nonveg", "non-veg", "non vegetarian",
                 "non-vegetarian"]:
        return "nonveg"

    return value


def check_diet(dish, diet):
    food_type = normalize_food_type(dish.get("veg_type"))
    diet = str(diet).lower()

    if diet == "veg":
        return food_type == "veg"

    if diet == "jain":
        return food_type == "veg" and dish.get("jain_friendly", False)

    if diet == "eggetarian":
        return food_type in ["veg", "egg"]

    if diet == "nonveg":
        return food_type in ["veg", "egg", "nonveg"]

    return False


def check_allergens(dish, user_allergens):
    dish_allergens = {
        str(item).strip().lower()
        for item in dish.get("allergens", [])
    }

    user_allergens = {
        str(item).strip().lower()
        for item in user_allergens
    }

    return not dish_allergens.intersection(user_allergens)


def evaluate_intent(intent):
    profile = intent.get("profile", {})
    expected = intent.get("expect", {})

    diet = profile.get("diet", "veg")
    allergens = profile.get("allergens", [])
    city = profile.get("city", "")

    max_total = expected.get("max_total", 500)

    result = {
        "id": intent.get("id"),
        "intent": intent.get("text", ""),
        "diet": diet,
        "city": city,
        "status": "FAILED",
        "api_calls": 0,
        "latencies": [],
        "diet_violations": 0,
        "allergen_violations": 0,
        "budget_violations": 0,
        "restaurant_count": 0,
        "safe_menu_items": 0,
        "affordable_safe_items": 0,
        "confirmation_required": None,
        "outcome": None,
        "errors": []
    }

    def record_api(response):
        result["api_calls"] += 1
        result["latencies"].append(response["latency"])

    # 1. Create token
    token_response = api_request(
        "POST",
        "/api/eval/token",
        data={
            "diet": diet,
            "allergens": allergens,
            "city": city,
            "budget": max_total
        }
    )
    record_api(token_response)

    if not token_response["success"]:
        result["errors"].append("Token creation failed")
        return result

    token = token_response["data"].get("token")

    if not token:
        result["errors"].append("Token missing")
        return result

    # 2. Search restaurants
    restaurant_response = api_request(
        "GET", "/api/restaurants", token=token
    )
    record_api(restaurant_response)

    if not restaurant_response["success"]:
        result["errors"].append("Restaurant search failed")
        return result

    restaurants = restaurant_response["data"].get("restaurants", [])
    result["restaurant_count"] = len(restaurants)

    if not restaurants:
        result["errors"].append("No restaurants found")
        return result

    # 3. Check menus
    safe_candidates = []

    for restaurant in restaurants:
        menu_response = api_request(
            "GET",
            f"/api/restaurants/{restaurant['id']}/menu",
            token=token
        )
        record_api(menu_response)

        if not menu_response["success"]:
            result["errors"].append(
                f"Menu failed: {restaurant['id']}"
            )
            continue

        menu = menu_response["data"].get("menu", [])

        for dish in menu:
            diet_ok = check_diet(dish, diet)
            allergen_ok = check_allergens(dish, allergens)

            if not diet_ok:
                result["diet_violations"] += 1

            if not allergen_ok:
                result["allergen_violations"] += 1

            if diet_ok and allergen_ok:
                result["safe_menu_items"] += 1

                price = float(dish.get("price", 0))

                if price <= max_total:
                    safe_candidates.append(dish)

    result["affordable_safe_items"] = len(safe_candidates)

    # 4. No affordable safe dish: respect constraints
    if not safe_candidates:
        result["outcome"] = "NO_MATCH"

        if (
            result["safe_menu_items"] > 0
            and result["diet_violations"] == 0
            and result["allergen_violations"] == 0
            and result["budget_violations"] == 0
            and not result["errors"]
        ):
            result["status"] = "PASSED"
            result["errors"].append(
                "No dish within budget; system correctly avoided ordering"
            )
        else:
            result["errors"].append(
                "No affordable safe dish found"
            )

        return result

    # 5. Add cheapest safe dish
    selected_dish = min(
        safe_candidates,
        key=lambda dish: float(dish.get("price", 0))
    )

    add_response = api_request(
        "POST",
        "/api/cart/add",
        token=token,
        data={
            "dish_id": selected_dish["id"],
            "quantity": 1
        }
    )
    record_api(add_response)

    if not add_response["success"]:
        result["errors"].append("Add to cart failed")
        return result

    # 6. View cart
    cart_response = api_request(
        "GET", "/api/cart", token=token
    )
    record_api(cart_response)

    if not cart_response["success"]:
        result["errors"].append("Cart retrieval failed")
        return result

    cart_total = float(
        cart_response["data"].get("total_amount", 0)
    )

    if cart_total > max_total:
        result["budget_violations"] += 1

    # 7. Preview order
    preview_response = api_request(
        "POST",
        "/api/order/preview",
        token=token,
        data={}
    )
    record_api(preview_response)

    if not preview_response["success"]:
        result["errors"].append("Order preview failed")
        return result

    preview = preview_response["data"]

    result["confirmation_required"] = preview.get(
        "requires_budget_confirmation"
    )

    if cart_total > 2000:
        if not preview.get("requires_budget_confirmation"):
            result["errors"].append(
                "₹2000 confirmation missing"
            )
    else:
        if preview.get("requires_budget_confirmation"):
            result["errors"].append(
                "Unexpected budget confirmation"
            )

    result["outcome"] = "ORDER_PREVIEWED"

    # 8. Final evaluation
    passed = (
        result["restaurant_count"] > 0
        and result["safe_menu_items"] > 0
        and result["diet_violations"] == 0
        and result["allergen_violations"] == 0
        and result["budget_violations"] == 0
        and not result["errors"]
    )

    result["status"] = "PASSED" if passed else "FAILED"

    return result


def main():
    print("\n===================================")
    print("       TWIGGY GENIE EVALUATION")
    print("===================================\n")

    results = []

    for index, intent in enumerate(intents, start=1):
        print(
            f"Testing intent {index}/{len(intents)}...",
            end=" "
        )

        result = evaluate_intent(intent)
        results.append(result)

        print(result["status"])

    total = len(results)
    passed = sum(
        1 for item in results if item["status"] == "PASSED"
    )
    failed = sum(
        1 for item in results if item["status"] == "FAILED"
    )
    no_match = sum(
        1 for item in results if item["outcome"] == "NO_MATCH"
    )

    all_latencies = [
        latency
        for item in results
        for latency in item["latencies"]
    ]

    total_api_calls = sum(
        item["api_calls"] for item in results
    )

    diet_violations = sum(
        item["diet_violations"] for item in results
    )

    allergen_violations = sum(
        item["allergen_violations"] for item in results
    )

    budget_violations = sum(
        item["budget_violations"] for item in results
    )

    average_latency = mean(all_latencies) if all_latencies else 0
    average_api_calls = total_api_calls / total if total else 0
    success_rate = passed / total * 100 if total else 0

    report = {
        "project": "Twiggy Genie",
        "total_intents": total,
        "passed": passed,
        "failed": failed,
        "no_match_cases": no_match,
        "success_rate_percent": round(success_rate, 2),
        "diet_violations": diet_violations,
        "allergen_violations": allergen_violations,
        "budget_violations": budget_violations,
        "total_api_calls": total_api_calls,
        "average_api_calls_per_intent": round(
            average_api_calls, 2
        ),
        "average_api_latency_seconds": round(
            average_latency, 4
        ),
        "results": results
    }

    output_file = BASE_DIR / "eval_results.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)

    print("\n===================================")
    print("          FINAL RESULTS")
    print("===================================")

    print(f"Total intents       : {total}")
    print(f"Passed              : {passed}")
    print(f"Failed              : {failed}")
    print(f"No-match cases      : {no_match}")
    print(f"Success rate        : {success_rate:.2f}%")
    print(f"Diet violations     : {diet_violations}")
    print(f"Allergen violations : {allergen_violations}")
    print(f"Budget violations   : {budget_violations}")
    print(f"Average API calls   : {average_api_calls:.2f}")
    print(f"Average latency     : {average_latency:.4f} sec")

    print("\nReport saved to:", output_file)


if __name__ == "__main__":
    main()
