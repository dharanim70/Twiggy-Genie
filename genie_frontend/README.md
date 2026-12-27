# Twiggy Genie

### AI-Powered Food Ordering Platform with Remote MCP Integration

## Project Overview

Twiggy Genie is an AI-powered food ordering platform that allows users to discover restaurants, explore menus, manage carts, preview orders, place orders, and track orders.

The project includes a FastAPI commerce backend, React frontend, SQLite database, and a remote MCP server that exposes food-ordering tools to MCP-compatible AI clients.

## Live Application

- **Frontend:** https://twiggy-genie-778209vek-twiggy-genie-8cb2.vercel.app
- **Backend API:** https://twiggy-genie-backend-zbgw.onrender.com
- **Swagger Docs:** https://twiggy-genie-backend-zbgw.onrender.com/docs
- **Remote MCP Endpoint:** https://twiggy-genie-mcp-7oiv.onrender.com/mcp
- **GitHub:** https://github.com/dharanim70/Twiggy-Genie

## Key Features

- Restaurant search by city and cuisine.
- Restaurant menu browsing.
- User authentication using bearer tokens.
- User profiles with diet and allergen preferences.
- Vegetarian, non-vegetarian, eggetarian, and Jain restrictions.
- Allergen validation.
- Shopping cart management.
- Order preview and confirmation.
- Budget confirmation for orders above ₹2,000.
- Order tracking and cancellation.
- Remote MCP server with 8 tools.
- Automated evaluation using 40 sample intents.

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| MCP Server | Python MCP SDK |
| API Testing | Swagger UI |
| MCP Testing | MCP Inspector |
| Deployment | Vercel, Render |
| Evaluation | Python |

## MCP Tools

The remote MCP server exposes 8 tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

**Transport:** Streamable HTTP

**Endpoint:** `https://twiggy-genie-mcp-7oiv.onrender.com/mcp`

All tools use bearer-token authentication.

## Getting a Test Token

Send a POST request to:

`https://twiggy-genie-backend-zbgw.onrender.com/api/eval/token`

Example JSON body:

```json
{
  "diet": "veg",
  "allergens": ["peanuts"],
  "city": "Hyderabad",
  "budget": 500
}
```

The API returns a bearer token:

```json
{
  "token": "YOUR_GENERATED_TOKEN"
}
```

Use the generated token when calling authenticated MCP tools.

## Local Installation and Setup

### 1. Clone Repository

```bash
git clone https://github.com/dharanim70/Twiggy-Genie.git
cd Twiggy-Genie
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Windows activation:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Start Backend

```bash
uvicorn backend.main:app --reload
```

Backend: `http://127.0.0.1:8000`

Swagger: `http://127.0.0.1:8000/docs`

### 5. Start MCP Server

Open another terminal:

```bash
python mcp_server/server.py
```

Local MCP endpoint: `http://127.0.0.1:8001/mcp`

### 6. Start Frontend

```bash
cd genie_frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173`

## Evaluation Results

The project was evaluated using 40 sample intents.

| Metric | Result |
|---|---:|
| Total intents | 40 |
| Passed | 40 |
| Failed | 0 |
| Success rate | 100% |
| Diet violations | 0 |
| Allergen violations | 0 |
| Budget violations | 0 |
| No-match cases | 1 |

The no-match case was handled by avoiding an unsafe or unsuitable order when no matching dish was available within the requested budget.

These results represent the project's reported sample evaluation, not the external hidden-test results.

## Deployment

- Frontend deployed on Vercel.
- Commerce backend deployed on Render.
- MCP server deployed separately on Render.
- Remote MCP connection verified using MCP Inspector.
- All 8 MCP tools are visible in the remote MCP server.

Note: Render free services may take additional time to wake up after inactivity.

## Future Improvements

- Improve conversational AI agent capabilities.
- Add online payment integration.
- Add real-time delivery partner tracking.
- Add voice-based food ordering.
- Improve restaurant recommendations.

## Project Status

The frontend, commerce backend, remote MCP server, 8 MCP tools, and sample evaluation are implemented and deployed.

