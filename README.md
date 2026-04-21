# Single Rider Multi-Package Delivery Optimization (TSP Web App)

## Overview
This project is a Python-based interactive web tool for optimizing delivery routes for a single rider delivering multiple packages from a single restaurant/source to multiple customers in one trip.

It models the roads as a weighted graph and solves the underlying TSP (Traveling Salesman Problem) exactly (Held-Karp) or approximately (Nearest Neighbor + 2-Opt), visualizing and comparing the solutions via an interactive web interface.

## Features
- Upload custom or real delivery/road networks in JSON format
- Exact and heuristic TSP solvers; compare total cost and runtime
- Visualizes the optimized route and entire graph (restaurant/customers highlighted)
- Performance scaling demo and runtime/cost charts included

## Main Technologies
- Backend: FastAPI, NetworkX, Matplotlib
- Frontend: Streamlit, requests

## How to Run
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Start backend:**
   ```bash
   uvicorn main:app --reload
   ```
3. **Start frontend in a separate terminal:**
   ```bash
   streamlit run frontend_app.py
   ```
4. Open your browser at `http://localhost:8501`

## JSON Input Format
```json
{
  "nodes": [
    {"id": "R", "label": "Restaurant", "type": "restaurant"},
    {"id": "C1", "label": "Alice", "type": "customer"}
    // ...more customer nodes
  ],
  "edges": [
    {"source": "R", "target": "C1", "weight": 3},
    {"source": "C1", "target": "C2", "weight": 5}
    // ...all road links, weighted by time/distance
  ]
}
```
- Node `type` must be either `restaurant` or `customer`.
- At least 1 restaurant and 1+ customers required.

## Contributing & Contact
For questions, bugs, or ideas, open an issue or PR.
