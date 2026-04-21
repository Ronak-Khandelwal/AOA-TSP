import networkx as nx

"""
Graph utilities: loading from JSON, building NetworkX graph, cost matrix calculations
"""

def load_graph_from_json(json_data):
    """
    Parse JSON input and construct weighted NetworkX graph.
    json_data: dict with 'nodes' and 'edges'.
    Returns: networkx.Graph
    """
    G = nx.Graph()
    for node in json_data['nodes']:
        G.add_node(node['id'], label=node.get('label'), type=node.get('type'))
    for edge in json_data['edges']:
        G.add_edge(edge['source'], edge['target'], weight=edge['weight'])
    return G

def get_restaurant_node(G):
    for n, data in G.nodes(data=True):
        if data.get('type') == 'restaurant':
            return n
    return None

def get_customer_nodes(G):
    return [n for n, data in G.nodes(data=True) if data.get('type') == 'customer']

def get_tsp_cost_matrix(G, restaurant, customers):
    """
    Returns cost matrix M for TSP solver:
    M[i][j] is min distance from nodes[i] to nodes[j]
    nodes = [restaurant] + customers
    """
    nodes = [restaurant] + customers
    n = len(nodes)
    matrix = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                try:
                    cost = nx.shortest_path_length(G, nodes[i], nodes[j], weight="weight")
                except nx.NetworkXNoPath:
                    cost = float('inf')
                matrix[i][j] = cost
    return matrix, nodes
