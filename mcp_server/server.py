
import os
import httpx

from mcp.server import MCPServer

mcp = MCPServer("Twiggy Genie")

API_URL = os.getenv(
    "API_URL",
    "https://twiggy-genie-backend-zbgw.onrender.com"
)

def get_headers(token: str):
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

@mcp.tool()
async def search_restaurants(token: str, city: str = "", cuisine: str = ""):
    """Search restaurants in the user's selected city."""
    params = {}
    if city:
        params["city"] = city
    if cuisine:
        params["cuisine"] = cuisine

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_URL}/api/restaurants",
            params=params,
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def get_menu(token: str, restaurant_id: str):
    """Get a restaurant menu filtered by user diet and allergens."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_URL}/api/restaurants/{restaurant_id}/menu",
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def add_to_cart(token: str, dish_id: str, quantity: int = 1):
    """Add a dish to the authenticated user's cart."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_URL}/api/cart/add",
            json={"dish_id": dish_id, "quantity": quantity},
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def view_cart(token: str):
    """View the authenticated user's cart and total."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_URL}/api/cart",
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def preview_order(token: str):
    """Preview the cart and create an order confirmation ID."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_URL}/api/order/preview",
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def place_order(
    token: str,
    confirmation_id: str,
    confirm_over_2000: bool = False
):
    """Place an order using a valid confirmation ID."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_URL}/api/order/place",
            json={
                "confirmation_id": confirmation_id,
                "confirm_over_2000": confirm_over_2000
            },
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def track_order(token: str, order_id: int):
    """Track the lifecycle status of an order."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_URL}/api/orders/{order_id}/track",
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

@mcp.tool()
async def cancel_order(token: str, order_id: int):
    """Cancel an eligible order."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_URL}/api/orders/{order_id}/cancel",
            headers=get_headers(token)
        )
        response.raise_for_status()
        return response.json()

if __name__ == "__main__":
    host = "0.0.0.0"
    port = int(os.getenv("PORT", "8001"))

    mcp.run(
        transport="streamable-http",
        host=host,
        port=port
    )