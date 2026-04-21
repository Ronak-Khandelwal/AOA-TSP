import streamlit as st
import requests
import json
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import time

API_URL = "http://localhost:8000"

st.title("Single Rider Multi-Package Delivery Optimization (TSP)")

uploaded_file = st.file_uploader("Upload Road Network & Deliveries JSON", type="json")

route_available = False

if uploaded_file is not None:
    # Upload graph
    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), 'application/json')}
    resp = requests.post(f"{API_URL}/upload-graph", files=files)
    if resp.status_code != 200:
        st.error(f"Error: {resp.json()['detail']}")
    else:
        info = resp.json()
        st.success(f"Uploaded! Nodes: {info['num_nodes']}, Edges: {info['num_edges']}")
        st.write(f"Restaurant: {info['restaurant_node']} | Customers: {info['customer_nodes']}")

        solver_choice = st.selectbox("Select TSP Algorithm", ["Held-Karp (Exact)", "Nearest Neighbor + 2-Opt (Heuristic)", "Compare Both"])
        if st.button("Optimize Route"):
            route_available = True
            route_success = False
            if solver_choice == "Compare Both":
                route_resp = requests.post(f"{API_URL}/compare-solvers")
                if route_resp.status_code != 200:
                    error_msg = route_resp.text
                    try:
                        error_detail = route_resp.json().get('detail', error_msg)
                    except:
                        error_detail = error_msg
                    st.error(f"Error: {error_detail}")
                else:
                    route_success = True
                    res = route_resp.json()
                    for method, vals in res.items():
                        st.subheader(f"{method.replace('_', ' ').title()}")
                        st.write(f"Cost: {vals['cost']} | Runtime (s): {vals['runtime_s']:.4f}")
                        st.write(f"Route: {vals['route']}")
            else:
                method = 'held-karp' if solver_choice.startswith('Held') else 'nn2opt'
                route_resp = requests.post(f"{API_URL}/optimize-route", params={"solver": method})
                if route_resp.status_code != 200:
                    error_msg = route_resp.text
                    try:
                        error_detail = route_resp.json().get('detail', error_msg)
                    except:
                        error_detail = error_msg
                    st.error(f"Error: {error_detail}")
                else:
                    route_success = True
                    res = route_resp.json()
                    st.write(f"Method: {res['method']}")
                    st.write(f"Cost: {res['cost']}")
                    st.write(f"Route: {res['route']}")
            # Fetch graph and route only if optimization succeeded
            if route_success:
                gr_resp = requests.get(f"{API_URL}/get-graph-with-route")
                if gr_resp.status_code == 200:
                    gr = gr_resp.json()
                    G = nx.Graph()
                    color_map = []
                    for n in gr['nodes']:
                        G.add_node(n['id'], label=n['label'], type=n['type'])
                        if n['type'] == 'restaurant':
                            color_map.append('skyblue')
                        else:
                            color_map.append('gold')
                    for e in gr['edges']:
                        G.add_edge(e['source'], e['target'], weight=e['weight'])
                    # Layout
                    pos = nx.spring_layout(G, seed=42)
                    fig, ax = plt.subplots(figsize=(7,5))
                    nx.draw_networkx(G, pos=pos, labels=nx.get_node_attributes(G,'label'), node_color=color_map, ax=ax, with_labels=True)
                    # Draw path
                    route = gr.get('route')
                    if route and len(route) > 1:
                        path_edges = [(route[i],route[i+1]) for i in range(len(route)-1)]
                        nx.draw_networkx_edges(G, pos, edgelist=path_edges, ax=ax, width=3, edge_color='red')
                    ax.set_axis_off()
                    st.pyplot(fig)
                    st.caption("Red path: optimized TSP delivery route. Blue node: restaurant. Gold: customers.")

# Performance Charts Section
def make_random_graph(num_customers):
    G = nx.fast_gnp_random_graph(n=1+num_customers, p=0.4, seed=42, directed=False)
    mapping = {0: "R"}
    mapping.update({i: f"C{i}" for i in range(1,1+num_customers)})
    G = nx.relabel_nodes(G, mapping)
    for (u, v) in G.edges:
        G[u][v]['weight'] = np.random.randint(1,10)
    # Node types
    for n in G.nodes:
        if n == "R":
            G.nodes[n]['type'] = 'restaurant'
        else:
            G.nodes[n]['type'] = 'customer'
        G.nodes[n]['label'] = n
    return G

def graph_to_json(G):
    nodes = [{'id': n, 'label': G.nodes[n]['label'], 'type': G.nodes[n]['type']} for n in G.nodes]
    edges = [{'source': u, 'target': v, 'weight': G[u][v]['weight']} for u,v in G.edges]
    return json.dumps({'nodes': nodes, 'edges': edges})

st.header("Solver Performance Demo (Scaling Test)")
with st.expander("Show demo performance scaling (synthetic random graphs)"):
    sizes = [4,6,8,10] # num customers (small for demo)
    hk_times, hk_costs, nn_times, nn_costs = [], [], [], []
    for n_c in sizes:
        G = make_random_graph(n_c)
        js = graph_to_json(G)
        # Upload
        files = {"file": ('graph.json', js, 'application/json')}
        requests.post(f"{API_URL}/upload-graph", files=files)
        # Held-Karp
        t0 = time.perf_counter()
        try:
            r1 = requests.post(f"{API_URL}/optimize-route", params={"solver": 'held-karp'})
            t1 = time.perf_counter()-t0
            if r1.status_code == 200:
                cost1 = r1.json().get('cost')
            else:
                cost1 = np.nan
        except:
            t1, cost1 = np.nan, np.nan
        hk_times.append(t1)
        hk_costs.append(cost1)
        # NN2Opt
        t0 = time.perf_counter()
        try:
            r2 = requests.post(f"{API_URL}/optimize-route", params={"solver": 'nn2opt'})
            t2 = time.perf_counter()-t0
            if r2.status_code == 200:
                cost2 = r2.json().get('cost')
            else:
                cost2 = np.nan
        except:
            t2, cost2 = np.nan, np.nan
        nn_times.append(t2)
        nn_costs.append(cost2)
    fig2, ax2 = plt.subplots(1,2,figsize=(12,4))
    ax2[0].plot(sizes, hk_times, label='Held-Karp', marker='o')
    ax2[0].plot(sizes, nn_times, label='NN+2Opt', marker='o')
    ax2[0].set_title('Runtime vs. Delivery Count')
    ax2[0].set_xlabel('Number of Customers')
    ax2[0].set_ylabel('Runtime (s)')
    ax2[0].legend()
    ax2[1].plot(sizes, hk_costs, label='Held-Karp', marker='o')
    ax2[1].plot(sizes, nn_costs, label='NN+2Opt', marker='o')
    ax2[1].set_title('Solution Cost vs. Delivery Count')
    ax2[1].set_xlabel('Number of Customers')
    ax2[1].set_ylabel('TSP Route Cost')
    ax2[1].legend()
    st.pyplot(fig2)
    st.caption('Demo: Performance charts reveal scaling tradeoffs between exact and heuristic solvers. (Small sizes for fast demo!)')
