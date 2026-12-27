\# Twiggy Genie 🍔



\### AI-Powered Food Ordering Platform with MCP Integration



\## Project Overview



Twiggy Genie is a food ordering platform that allows users to discover restaurants, explore menus, manage carts, preview orders, place orders, and track their orders.



The project includes a FastAPI backend, React frontend, SQLite database, and an MCP server that exposes food-ordering tools to MCP-compatible AI clients.



\## Key Features



\- Restaurant search by city.

\- Restaurant menu browsing.

\- User authentication using bearer tokens.

\- User profiles with diet and allergen preferences.

\- Vegetarian, non-vegetarian, eggetarian, and Jain food restrictions.

\- Allergen validation.

\- Add and view cart items.

\- Order preview and placement.

\- Budget confirmation for orders above ₹2,000.

\- Order tracking and cancellation.

\- MCP server with 8 food-ordering tools.

\- Automated evaluation using 40 sample intents.



\## Technologies Used



| Component | Technology |

|---|---|

| Frontend | React, Vite |

| Backend | Python, FastAPI |

| Database | SQLite |

| ORM | SQLAlchemy |

| MCP Server | Python MCP SDK |

| API Testing | Swagger UI, MCP Inspector |

| Evaluation | Python |



\## Project Structure



```text

Twiggy\_Genie/

│

├── backend/

│   ├── main.py

│   ├── auth.py

│   ├── models.py

│   ├── database.py

│   └── commerce.py

│

├── mcp\_server/

│   └── server.py

│

├── genie\_frontend/

│   ├── src/

│   ├── public/

│   └── package.json

│

├── dataset/

│   ├── restaurants.json

│   ├── dishes.json

│   └── intents.json

│

├── eval.py

├── eval\_results.json

└── README.md

```



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd Twiggy\_Genie

```



\### 2. Create Python virtual environment



```bash

python -m venv venv

```



Activate it on Windows:



```powershell

venv\\Scripts\\activate

```



\### 3. Start the backend



Install the backend dependencies required by the project, then run:



```bash

uvicorn backend.main:app --reload

```



Backend URL:



`http://127.0.0.1:8000`



Swagger documentation:



`http://127.0.0.1:8000/docs`



\### 4. Start the MCP server



Open another terminal and run the MCP server using the project's configured Python environment and dependencies.



MCP endpoint:



`http://127.0.0.1:8001/mcp`



\### 5. Start the frontend



Open another terminal:



```bash

cd genie\_frontend

npm install

npm run dev

```



Frontend URL:



`http://localhost:5173`



\## MCP Tools



The MCP server provides these 8 tools:



1\. `search\_restaurants`

2\. `get\_menu`

3\. `add\_to\_cart`

4\. `view\_cart`

5\. `preview\_order`

6\. `place\_order`

7\. `track\_order`

8\. `cancel\_order`



\## Evaluation Results



The project was tested using 40 sample evaluation intents.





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



The no-match case was handled by correctly avoiding an order when no safe dish was available within the requested budget.



\## Future Improvements



\- Integrate a conversational AI agent with the MCP server.

\- Add online payment integration.

\- Add live delivery partner tracking.

\- Deploy the application to a cloud platform.

\- Improve restaurant recommendations.



\## Project Status



Core backend, frontend, MCP tools, and automated evaluation are implemented and tested.

