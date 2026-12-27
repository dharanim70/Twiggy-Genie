
import { useState } from "react";
import "./App.css";

const API = "https://twiggy-genie-backend-zbgw.onrender.com";

function App() {
  const [city, setCity] = useState("Bengaluru");
  const [restaurants, setRestaurants] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);
  const [menu, setMenu] = useState([]);
  const [cart, setCart] = useState([]);
  const [cartTotal, setCartTotal] = useState(0);
  const [token, setToken] = useState("");
  const [loading, setLoading] = useState(false);
  const [orderPreview, setOrderPreview] = useState(null);
  const [lastOrder, setLastOrder] = useState(null);

  const [trackingId, setTrackingId] = useState("");
  const [trackingResult, setTrackingResult] = useState(null);

  const [profile, setProfile] = useState(null);
  const [profileLoading, setProfileLoading] = useState(false);

  const [status, setStatus] = useState(
    "Welcome! Search restaurants to explore their menus."
  );

  const authHeaders = () => ({
    "Content-Type": "application/json",
    Authorization: `Bearer ${token.trim()}`
  });

  // Search restaurants
  const searchRestaurants = async () => {
    setLoading(true);
    setStatus("Searching restaurants...");

    try {
      const response = await fetch(
        `${API}/restaurants?city=${encodeURIComponent(city)}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Restaurant search failed");
      }

      setRestaurants(data.restaurants || []);
      setSelectedRestaurant(null);
      setMenu([]);

      setStatus(`${data.count} restaurants found in ${city}.`);
    } catch (error) {
      setStatus(error.message);
    } finally {
      setLoading(false);
    }
  };

  // Load menu with diet and allergen restrictions
  const openMenu = async (restaurant) => {
    if (!token.trim()) {
      setStatus("Please enter your evaluation token first.");
      return;
    }

    setLoading(true);
    setSelectedRestaurant(null);
    setMenu([]);

    setStatus(`Loading ${restaurant.name} menu...`);

    try {
      const response = await fetch(
        `${API}/api/restaurants/${restaurant.id}/menu`,
        {
          method: "GET",
          headers: authHeaders()
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Menu loading failed");
      }

      setSelectedRestaurant(data.restaurant);
      setMenu(data.menu || []);

      setStatus(
        `${data.menu?.length || 0} dishes available based on your food preferences.`
      );
    } catch (error) {
      setStatus(error.message);
    } finally {
      setLoading(false);
    }
  };

  // Fetch cart
  const loadCart = async () => {
    if (!token.trim()) {
      setStatus("Enter your evaluation token first.");
      return false;
    }

    try {
      const response = await fetch(`${API}/api/cart`, {
        headers: authHeaders()
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load cart");
      }

      setCart(data.items || []);
      setCartTotal(data.total_amount || 0);

      return true;
    } catch (error) {
      setStatus(error.message);
      return false;
    }
  };

  // Add dish to cart
  const addToCart = async (dish) => {
    if (!token.trim()) {
      setStatus("Enter your evaluation token before adding food.");
      return;
    }

    try {
      const response = await fetch(`${API}/api/cart/add`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({
          dish_id: dish.id,
          quantity: 1
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not add item");
      }

      await loadCart();

      setOrderPreview(null);
      setStatus(`${dish.name} added to cart successfully!`);
    } catch (error) {
      setStatus(error.message);
    }
  };

  // Preview order
  const previewOrder = async () => {
    if (!token.trim()) {
      setStatus("Enter your evaluation token first.");
      return;
    }

    setLoading(true);
    setStatus("Preparing your order preview...");

    try {
      const response = await fetch(`${API}/api/order/preview`, {
        method: "POST",
        headers: authHeaders()
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to preview order");
      }

      setOrderPreview(data);
      setStatus("Order preview is ready. Please review before placing.");
    } catch (error) {
      setStatus(error.message);
    } finally {
      setLoading(false);
    }
  };

  // Place order
  const placeOrder = async () => {
    if (!orderPreview?.confirmation_id) {
      setStatus("Please preview your order first.");
      return;
    }

    let confirmOver2000 = false;

    if (orderPreview.requires_budget_confirmation) {
      const approved = window.confirm(
        `Your order total is ₹${orderPreview.total_amount}, above ₹2000. Continue?`
      );

      if (!approved) {
        setStatus("Order cancelled. Your cart is unchanged.");
        return;
      }

      confirmOver2000 = true;
    } else {
      const approved = window.confirm(
        `Confirm your order for ₹${orderPreview.total_amount}?`
      );

      if (!approved) {
        setStatus("Order not placed.");
        return;
      }
    }

    setLoading(true);

    try {
      const response = await fetch(`${API}/api/order/place`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({
          confirmation_id: orderPreview.confirmation_id,
          confirm_over_2000: confirmOver2000
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Order placement failed");
      }

      setLastOrder(data);
      setTrackingId(String(data.order_id));
      setTrackingResult(data);

      setOrderPreview(null);
      setCart([]);
      setCartTotal(0);

      setStatus(
        `Order placed successfully! Order ID: ${data.order_id}`
      );
    } catch (error) {
      setStatus(error.message);
    } finally {
      setLoading(false);
    }
  };

  // Track order
  const trackOrder = async () => {
    if (!token.trim()) {
      setStatus("Enter your evaluation token first.");
      return;
    }

    if (!trackingId.trim()) {
      setStatus("Please enter your Order ID.");
      return;
    }

    setLoading(true);
    setStatus("Tracking your order...");

    try {
      const response = await fetch(
        `${API}/api/orders/${encodeURIComponent(trackingId)}/track`,
        {
          method: "GET",
          headers: authHeaders()
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to track order");
      }

      setTrackingResult(data);
      setStatus("Order tracking details loaded successfully.");
    } catch (error) {
      setTrackingResult(null);
      setStatus(error.message);
    } finally {
      setLoading(false);
    }
  };

  // Cancel order
  const cancelOrder = async () => {
    if (!token.trim()) {
      setStatus("Enter your evaluation token first.");
      return;
    }

    if (!trackingId.trim()) {
      setStatus("Please enter your Order ID.");
      return;
    }

    const approved = window.confirm(
      `Are you sure you want to cancel order ${trackingId}?`
    );

    if (!approved) return;

    setLoading(true);
    setStatus("Cancelling your order...");

    try {
      const response = await fetch(
        `${API}/api/orders/${encodeURIComponent(trackingId)}/cancel`,
        {
          method: "POST",
          headers: authHeaders()
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Order cancellation failed");
      }

      setTrackingResult(data);
      setStatus("Order cancellation completed successfully.");
    } catch (error) {
      setStatus(error.message);
    } finally {
      setLoading(false);
    }
  };

  // Load user profile
  const loadProfile = async () => {
    if (!token.trim()) {
      setStatus("Enter your evaluation token first.");
      return;
    }

    setProfileLoading(true);
    setStatus("Loading your profile...");

    try {
      const response = await fetch(`${API}/api/me`, {
        method: "GET",
        headers: authHeaders()
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load user profile");
      }

      setProfile(data);
      setStatus("Your profile loaded successfully.");

    } catch (error) {
      setProfile(null);
      setStatus(error.message);
    } finally {
      setProfileLoading(false);
    }
  };

  const orderStatus =
    trackingResult?.status ||
    trackingResult?.order_status ||
    "Unknown";

  return (
    <div className="app">

      <aside className="sidebar">
        <h2>🌱 Twiggy Genie</h2>

        <p className="tagline">
          Your AI Food Companion
        </p>

        <div className="side-info">
          <h4>EXPLORE</h4>
          <p>🍽️ Restaurants</p>
          <p>🥗 Food Menu</p>
          <p>🛒 Shopping Cart</p>
          <p>📦 Order Tracking</p>
          <p>👤 User Profile</p>
        </div>

        <div className="profile">
          <div className="avatar">U</div>
          <div>
            <strong>{profile?.name || "Food Lover"}</strong>
            <small>{profile?.email || "Guest User"}</small>
          </div>
        </div>
      </aside>

      <main className="main">

        <header className="header">
          <div>
            <h3>AI Food Assistant</h3>
            <span>● Backend Connected</span>
          </div>

          <div className="cart-button">
            🛒 Cart: {
              cart.reduce(
                (sum, item) => sum + item.quantity,
                0
              )
            }
          </div>
        </header>

        <section className="chat-area">

          <div className="welcome">
            <div className="food-icon">🍜</div>
            <h1>Discover Delicious Food</h1>
            <p>
              Find restaurants and order your favourite meals.
            </p>
          </div>

          {/* Restaurant Search */}
          <div className="search-section">
            <h3>Find Restaurants</h3>

            <div className="search-controls">
              <select
                value={city}
                onChange={(e) => setCity(e.target.value)}
              >
                <option>Bengaluru</option>
                <option>Chennai</option>
                <option>Mumbai</option>
                <option>Delhi</option>
                <option>Hyderabad</option>
                <option>Pune</option>
              </select>

              <button
                onClick={searchRestaurants}
                disabled={loading}
              >
                Search
              </button>
            </div>
          </div>

          <div className="status-message">
            {status}
          </div>

          {/* Restaurant List */}
          {restaurants.length > 0 && (
            <section className="content-section">
              <h3>Available Restaurants</h3>

              <div className="food-grid">
                {restaurants.slice(0, 12).map((restaurant) => (
                  <div
                    className="food-card"
                    key={restaurant.id}
                  >
                    <div className="card-icon">🍽️</div>

                    <h4>{restaurant.name}</h4>
                    <p>📍 {restaurant.city}</p>
                    <p>🍴 {restaurant.cuisine}</p>
                    <p>⭐ {restaurant.rating}</p>

                    <p>
                      {restaurant.is_open
                        ? "🟢 Open"
                        : "🔴 Closed"}
                    </p>

                    <button
                      onClick={() => openMenu(restaurant)}
                      disabled={loading}
                    >
                      View Menu
                    </button>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Filtered Restaurant Menu */}
          {selectedRestaurant && (
            <section className="content-section">
              <h3>{selectedRestaurant.name} – Menu</h3>

              <p>
                📍 {selectedRestaurant.city} |
                ⭐ {selectedRestaurant.rating}
              </p>

              <h4>Total Dishes Available: {menu.length}</h4>

              {menu.length === 0 ? (
                <p>No dishes match your food preferences.</p>
              ) : (
                <div className="food-grid">
                  {menu.map((dish) => (
                    <div
                      className="food-card"
                      key={dish.id}
                    >
                      <div className="card-icon">
                        {dish.veg_type === "veg"
                          ? "🥗"
                          : dish.veg_type === "egg"
                          ? "🥚"
                          : "🍗"}
                      </div>

                      <h4>{dish.name}</h4>

                      <p>
                        {dish.veg_type === "veg"
                          ? "🟢 Vegetarian"
                          : dish.veg_type === "egg"
                          ? "🥚 Egg"
                          : "🔴 Non-Vegetarian"}
                      </p>

                      <p>
                        {dish.jain_friendly
                          ? "🙏 Jain Friendly"
                          : ""}
                      </p>

                      <p>💰 ₹{dish.price}</p>
                      <p>⭐ {dish.rating}</p>
                      <p>⏱️ {dish.prep_minutes} minutes</p>

                      <p>
                        Allergens:{" "}
                        {dish.allergens?.length
                          ? dish.allergens.join(", ")
                          : "None listed"}
                      </p>

                      <button
                        onClick={() => addToCart(dish)}
                        disabled={loading}
                      >
                        + Add to Cart
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}

          {/* Backend Cart */}
          <section className="content-section cart-section">
            <h3>🛒 Your Cart</h3>

            <button
              onClick={loadCart}
              disabled={loading}
            >
              Refresh Cart
            </button>

            {cart.length === 0 ? (
              <p>Your cart is empty. Explore the menu!</p>
            ) : (
              <>
                {cart.map((item, index) => (
                  <div
                    className="cart-item"
                    key={item.dish_id || index}
                  >
                    <span>
                      {item.name} × {item.quantity}
                    </span>

                    <strong>₹{item.subtotal}</strong>
                  </div>
                ))}

                <h3>Total: ₹{cartTotal}</h3>

                <button
                  onClick={previewOrder}
                  disabled={loading}
                >
                  Preview Order
                </button>
              </>
            )}
          </section>

          {/* Order Preview */}
          {orderPreview && (
            <section className="content-section">
              <h3>📋 Order Preview</h3>

              {orderPreview.items?.map((item, index) => (
                <div
                  className="cart-item"
                  key={item.dish_id || index}
                >
                  <span>
                    {item.name} × {item.quantity}
                  </span>

                  <strong>₹{item.subtotal}</strong>
                </div>
              ))}

              <h3>
                Total Amount: ₹{orderPreview.total_amount}
              </h3>

              <p>Your Budget: ₹{orderPreview.budget}</p>

              {orderPreview.requires_budget_confirmation && (
                <p>
                  ⚠️ Your order is above ₹2000.
                  Extra confirmation is required.
                </p>
              )}

              <button
                onClick={placeOrder}
                disabled={loading}
              >
                Confirm & Place Order
              </button>
            </section>
          )}

          {/* Successful Order */}
          {lastOrder && (
            <section className="content-section">
              <h3>✅ Order Successfully Placed!</h3>
              <p>Order ID: {lastOrder.order_id}</p>
              <p>Status: {lastOrder.status}</p>
              <p>Total: ₹{lastOrder.total_amount}</p>
            </section>
          )}

          {/* Order Tracking */}
          <section className="content-section">
            <h3>📦 Track Your Order</h3>

            <input
              type="number"
              min="1"
              placeholder="Enter your Order ID"
              value={trackingId}
              onChange={(e) => setTrackingId(e.target.value)}
            />

            <div className="search-controls">
              <button
                onClick={trackOrder}
                disabled={loading}
              >
                Track Order
              </button>

              <button
                onClick={cancelOrder}
                disabled={loading}
              >
                Cancel Order
              </button>
            </div>

            {trackingResult && (
              <div className="cart-item">
                <div>
                  <h4>
                    Order #{trackingResult.order_id || trackingId}
                  </h4>

                  <p>
                    Status: <strong>{orderStatus}</strong>
                  </p>

                  {trackingResult.total_amount !== undefined && (
                    <p>
                      Total: ₹{trackingResult.total_amount}
                    </p>
                  )}
                </div>
              </div>
            )}
          </section>

          {/* Authentication */}
          <section className="token-section">
            <h4>Evaluation Authentication</h4>

            <input
              type="password"
              placeholder="Paste your evaluation token"
              value={token}
              onChange={(e) => setToken(e.target.value)}
            />

            <small>
              Your token is used to authenticate cart and order requests.
            </small>
          </section>

          {/* User Profile */}
          <section className="content-section">
            <h3>👤 Your Food Profile</h3>

            <p>
              Load your saved food preferences using your evaluation token.
            </p>

            <button
              onClick={loadProfile}
              disabled={profileLoading || loading}
            >
              {profileLoading
                ? "Loading Profile..."
                : "Load My Profile"}
            </button>

            {profile && (
              <div
                className="cart-item"
                style={{ marginTop: "16px" }}
              >
                <div>
                  <h4>{profile.name || "Twiggy Genie User"}</h4>
                  <p>Email: {profile.email || "Not available"}</p>
                  <p>City: {profile.city || "Not set"}</p>
                  <p>Food Preference: {profile.diet || "Not set"}</p>

                  <p>
                    Allergens:{" "}
                    {profile.allergens?.length
                      ? profile.allergens.join(", ")
                      : "None"}
                  </p>

                  <p>
                    Budget: ₹{profile.budget ?? "Not set"}
                  </p>
                </div>
              </div>
            )}
          </section>

          <p className="footer-text">
            Twiggy Genie AI • Smart Food Ordering Assistant
          </p>

        </section>
      </main>
    </div>
  );
}

export default App;
