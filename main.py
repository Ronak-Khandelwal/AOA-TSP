from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import json
import time
from app.graph_utils import load_graph_from_json, get_restaurant_node, get_customer_nodes, get_tsp_cost_matrix
from app.tsp_solver import held_karp_tsp, nn_2opt_tsp

app = FastAPI()

graph_storage = {'G': None, 'nodes_order': None, 'latest_route': None}

@app.get("/")
def read_root():
    return {"message": "TSP Delivery Optimizer Backend is running."}

@app.post("/upload-graph")
def upload_graph(file: UploadFile = File(...)):
    if file.content_type != 'application/json':
        raise HTTPException(status_code=400, detail="Only JSON files are accepted.")
    raw = file.file.read()
    try:
        data = json.loads(raw)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {str(e)}")
    G = load_graph_from_json(data)
    graph_storage['G'] = G
    restaurant = get_restaurant_node(G)
    customers = get_customer_nodes(G)
    graph_storage['nodes_order'] = [restaurant] + customers
    graph_storage['latest_route'] = None
    return JSONResponse(content={
        "num_nodes": G.number_of_nodes(),
        "num_edges": G.number_of_edges(),
        "restaurant_node": restaurant,
        "customer_nodes": customers
    })

@app.post("/optimize-route")
def optimize_route(solver: str = "held-karp"):
    if graph_storage['G'] is None:
        raise HTTPException(status_code=400, detail="No graph uploaded. Upload graph before optimizing.")
    G = graph_storage['G']
    restaurant = get_restaurant_node(G)
    customers = get_customer_nodes(G)
    matrix, node_order = get_tsp_cost_matrix(G, restaurant, customers)
    graph_storage['nodes_order'] = node_order
    # choose solver
    if solver == "held-karp":
        cost, tour = held_karp_tsp(matrix)
        method = "Held-Karp (exact DP)"
    elif solver == "nn2opt":
        cost, tour = nn_2opt_tsp(matrix)
        method = "Nearest Neighbor + 2-Opt (heuristic)"
    else:
        raise HTTPException(status_code=400, detail="Unknown solver type.")
    # map tour back to node ids
    route_ids = [node_order[i] for i in tour]
    graph_storage['latest_route'] = route_ids
    return JSONResponse(content={
        "method": method,
        "cost": cost,
        "route": route_ids
    })

@app.post("/compare-solvers")
def compare_solvers():
    if graph_storage['G'] is None:
        raise HTTPException(status_code=400, detail="No graph uploaded. Upload graph before comparing solvers.")
    G = graph_storage['G']
    restaurant = get_restaurant_node(G)
    customers = get_customer_nodes(G)
    matrix, node_order = get_tsp_cost_matrix(G, restaurant, customers)
    # Held-Karp
    start = time.perf_counter()
    try:
        hk_cost, hk_tour = held_karp_tsp(matrix)
        hk_route = [node_order[i] for i in hk_tour]
        hk_time = time.perf_counter() - start
    except Exception as e:
        hk_cost, hk_route, hk_time = None, None, None
    # NN+2Opt
    start2 = time.perf_counter()
    nn_cost, nn_tour = nn_2opt_tsp(matrix)
    nn_route = [node_order[i] for i in nn_tour]
    nn_time = time.perf_counter() - start2
    # Store last computed route (choose shorter)
    best = nn_route
    if hk_cost is not None and hk_cost < nn_cost:
        best = hk_route
    graph_storage['latest_route'] = best
    return JSONResponse(content={
        "held_karp": {"cost": hk_cost, "route": hk_route, "runtime_s": hk_time},
        "nn_2opt": {"cost": nn_cost, "route": nn_route, "runtime_s": nn_time}
    })

@app.get("/get-graph-with-route")
def get_graph_with_route():
    G = graph_storage['G']
    if G is None:
        raise HTTPException(status_code=404, detail="No graph uploaded.")
    nodes = [{"id": n, "label": G.nodes[n].get('label'), "type": G.nodes[n].get('type'), "pos": None} for n in G.nodes]
    edges = [{"source": u, "target": v, "weight": G[u][v]['weight']} for u,v in G.edges]
    route = graph_storage.get('latest_route')
    return JSONResponse(content={
        "nodes": nodes,
        "edges": edges,
        "route": route
    })

# Future endpoints:
# - /results : GET optimized routes/metrics
