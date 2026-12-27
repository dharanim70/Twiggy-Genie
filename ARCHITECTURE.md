# Twiggy Genie – System Architecture

## 1. Project Overview

Twiggy Genie is an AI-powered food ordering platform that allows users to search restaurants, explore menus, manage carts, place orders, and track order status.

The system consists of three main components:

1. Twiggy Commerce API
2. Twiggy MCP Server
3. Genie Web Application

## 2. System Architecture Diagram

```mermaid
flowchart TD
    A[User] --> B[Genie React Web App]
    A --> C[External AI Assistant]
    B --> D[Genie Agent / MCP Tools]
    C --> E[Remote MCP Server]
    D --> E
    E --> F[FastAPI Commerce Backend]
    F --> G[SQLite Database]
    F --> H[Order Status Simulator]
    I[Dataset JSON / CSV] --> F
```

## 3. Main Components

### 3.1 Twiggy Commerce API

Technology: Python, FastAPI, SQLAlchemy and SQLite.

Responsibilities:

- User authentication and profile management.
- Restaurant search and filtering.
- Menu retrieval.
- Cart management.
- Order preview and placement.
- Order tracking and cancellation.
- Diet and allergen validation.
- Budget confirmation.

### 3.2 Twiggy MCP Server

Technology: Python MCP SDK.

Transport: Streamable HTTP.

Responsibilities:

- Exposes commerce operations as MCP tools.
- Authenticates users using bearer tokens.
- Communicates with the Commerce API.
- Maintains user-specific ordering operations.

The server exposes eight tools:

1. search_restaurants
2. get_menu
3. add_to_cart
4. view_cart
5. preview_order
6. place_order
7. track_order
8. cancel_order

Remote endpoint:

https://twiggy-genie-mcp-7oiv.onrender.com/mcp

### 3.3 Genie Web Application

Technology: React and Vite.

Responsibilities:

- Provides the user interface.
- Allows restaurant discovery.
- Displays menus and food items.
- Manages shopping cart operations.
- Supports order placement and tracking.

## 4. Data Flow

1. User interacts with the Genie web application or an MCP-compatible AI assistant.
2. The request is sent through the available application or MCP tools.
3. The MCP server forwards authenticated requests to the Commerce API.
4. The backend validates user preferences and ordering restrictions.
5. SQLAlchemy communicates with the SQLite database.
6. The backend returns the result.
7. The application displays the response to the user.

## 5. Database Design

Main entities:

- User – stores user authentication and profile information.
- Restaurant – stores restaurant information.
- Dish – stores menu items, prices, diet categories and allergens.
- Cart – stores user cart information.
- Order – stores order details and status.
- Order Items – stores individual dishes associated with an order.

Every cart and order is associated with its respective user.

## 6. Security and Guardrails

The system implements:

- Bearer-token authentication.
- User-specific cart and order access.
- Diet restriction validation.
- Allergen restriction validation.
- Budget confirmation for orders above ₹2,000.
- Order preview before order placement.
- Confirmation ID validation before placing an order.

## 7. Order Lifecycle

The order status simulator supports the following lifecycle:

```text
PLACED
   |
ACCEPTED
   |
PREPARING
   |
OUT_FOR_DELIVERY
   |
DELIVERED
```

Eligible orders can also be cancelled.

## 8. Deployment Architecture

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Commerce Backend | Render |
| MCP Server | Render |
| Database | SQLite |

Live URLs:

- Frontend: https://twiggy-genie-778209vek-twiggy-genie-8cb2.vercel.app
- Backend: https://twiggy-genie-backend-zbgw.onrender.com
- MCP: https://twiggy-genie-mcp-7oiv.onrender.com/mcp

## 9. Design Decisions and Trade-offs

### FastAPI

FastAPI was selected because it provides API development, validation and automatic Swagger documentation.

### SQLite

SQLite was selected for simple database setup and development. It avoids the need for a separate database server.

### MCP Integration

The MCP server exposes commerce operations through standardized tools so that MCP-compatible AI clients can access the food-ordering functionality.

### Separate Deployment

The frontend, backend and MCP server are deployed independently. This makes each component easier to maintain and update.

## 10. Testing and Evaluation

The project was tested using 40 sample evaluation intents.

Reported results:

- Passed: 40
- Failed: 0
- Sample success rate: 100%
- Diet violations: 0
- Allergen violations: 0
- Budget violations: 0

Remote MCP connectivity was verified using MCP Inspector, and all eight tools were visible.

## 11. Conclusion

Twiggy Genie demonstrates an integrated food-ordering platform with a commerce backend, a web application and a remote MCP server. It provides a foundation for AI-assisted food ordering through standardized MCP tools.
