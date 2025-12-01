from flask import Flask, jsonify, request
from flask_cors import CORS
import heapq
import random

app = Flask(__name__)
# Allow cross-origin requests from your frontend (running on the same machine)
CORS(app)

# ----------------------------------------------------
# 1. GRAPH DEFINITION (UPDATED FOR MUMBAI COORDS)
# ----------------------------------------------------

# Approximate Lat/Lon pairs for locations in Mumbai (e.g., Colaba, BKC, Powai, Thane, etc.)
# Coordinates are in degrees North (latitude) and East (longitude)
MUMBAI_NODE_COORDS = {
    # Central/South Mumbai
    'A': {'name': 'Colaba', 'lat': 18.921, 'lon': 72.818},
    'B': {'name': 'Nariman Point', 'lat': 18.926, 'lon': 72.822},
    'C': {'name': 'Churchgate', 'lat': 18.937, 'lon': 72.826},
    'D': {'name': 'Lower Parel', 'lat': 18.995, 'lon': 72.828},
    'E': {'name': 'Bandra Kurla (BKC)', 'lat': 19.055, 'lon': 72.858},
    
    # Western Suburbs
    'F': {'name': 'Bandra West', 'lat': 19.058, 'lon': 72.828},
    'G': {'name': 'Juhu', 'lat': 19.106, 'lon': 72.827},
    'H': {'name': 'Andheri East', 'lat': 19.117, 'lon': 72.855},
    'I': {'name': 'Goregaon', 'lat': 19.176, 'lon': 72.846},
    
    # Eastern Suburbs
    'J': {'name': 'Sion', 'lat': 19.043, 'lon': 72.863},
    'K': {'name': 'Vikhroli', 'lat': 19.091, 'lon': 72.930},
    'L': {'name': 'Ghatkopar', 'lat': 19.085, 'lon': 72.908},
    'M': {'name': 'Powai', 'lat': 19.119, 'lon': 72.907},
    
    # Thane/Beyond
    'N': {'name': 'Mulund', 'lat': 19.183, 'lon': 72.955},
    'Z': {'name': 'Thane', 'lat': 19.218, 'lon': 72.977},
}

# Define the default travel time (weights) between nodes in minutes (e.g., clear traffic)
# Key format: 'Node1-Node2'
DEFAULT_EDGE_WEIGHTS = {
    # South/Central connections
    'A-B': 3, 'B-A': 3, 'B-C': 4, 'C-B': 4, 'C-D': 8, 'D-C': 8, 'D-E': 10, 'E-D': 10,
    
    # Western/Eastern Suburb connections
    'E-F': 5, 'F-E': 5, 'F-G': 6, 'G-F': 6, 'G-H': 7, 'H-G': 7, 'H-I': 9, 'I-H': 9,
    
    # East/West connections (across Vashi/Sion area)
    'D-J': 7, 'J-D': 7, 'E-J': 6, 'J-E': 6, 'J-K': 10, 'K-J': 10,
    
    # Internal East connections
    'K-L': 4, 'L-K': 4, 'L-M': 5, 'M-L': 5,
    
    # Northward connections to Thane
    'M-N': 10, 'N-M': 10, 'N-Z': 8, 'Z-N': 8,
    
    # Direct long-distance links
    'A-J': 15, 'J-A': 15,
    'H-M': 12, 'M-H': 12,
}

# The current state of traffic (weights) on the graph
CURRENT_EDGE_WEIGHTS = DEFAULT_EDGE_WEIGHTS.copy()

# ----------------------------------------------------
# 2. DIJKSTRA'S ALGORITHM IMPLEMENTATION
# ----------------------------------------------------

def find_shortest_path(start_node, end_node):
    """
    Finds the shortest path between start_node and end_node using Dijkstra's algorithm.
    Uses the CURRENT_EDGE_WEIGHTS for travel times.
    """
    
    # Create the graph structure from the edge weights
    graph = {node: {} for node in MUMBAI_NODE_COORDS}
    for edge, weight in CURRENT_EDGE_WEIGHTS.items():
        n1, n2 = edge.split('-')
        graph[n1][n2] = weight

    # Dijkstra's setup
    distances = {node: float('inf') for node in graph}
    distances[start_node] = 0
    previous_nodes = {node: None for node in graph}
    
    # Priority queue stores (distance, node)
    priority_queue = [(0, start_node)]
    
    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        # If we've already found a shorter path, skip
        if current_distance > distances[current_node]:
            continue

        for neighbor, weight in graph[current_node].items():
            new_distance = current_distance + weight
            
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous_nodes[neighbor] = current_node
                heapq.heappush(priority_queue, (new_distance, neighbor))

    # Reconstruct the path
    path = []
    current = end_node
    while current is not None:
        path.append(current)
        current = previous_nodes[current]

    path.reverse()
    
    if distances[end_node] == float('inf'):
        return None, float('inf') # No path found
    
    return path, distances[end_node]

# ----------------------------------------------------
# 3. FLASK ROUTES
# ----------------------------------------------------

@app.route('/nodes', methods=['GET'])
def get_nodes():
    """
    Returns the list of all nodes (locations) for the frontend dropdowns/list.
    """
    nodes_list = [
        {'id': node_id, 'name': data['name']}
        for node_id, data in MUMBAI_NODE_COORDS.items()
    ]
    return jsonify(nodes_list)

@app.route('/optimize-route', methods=['POST'])
def optimize_route():
    """
    Finds the optimal (shortest time) route based on current traffic.
    """
    data = request.get_json()
    start_node = data.get('start')
    end_node = data.get('end')

    if not start_node or not end_node:
        return jsonify({"success": False, "message": "Start and end nodes are required."}), 400

    path_ids, distance = find_shortest_path(start_node, end_node)

    if not path_ids or distance == float('inf'):
        return jsonify({"success": False, "message": f"No path found from {start_node} to {end_node}."}), 404

    # Format output coordinates for the map
    route_coords = [
        {'id': node_id, 'name': MUMBAI_NODE_COORDS[node_id]['name'], 
         'lat': MUMBAI_NODE_COORDS[node_id]['lat'], 
         'lon': MUMBAI_NODE_COORDS[node_id]['lon']}
        for node_id in path_ids
    ]

    return jsonify({
        "success": True,
        "path_ids": path_ids,
        "distance_minutes": round(distance, 2),
        "route_coords": route_coords,
        "traffic_state": CURRENT_EDGE_WEIGHTS # Return current traffic for display
    })

@app.route('/update-traffic', methods=['POST'])
def update_traffic():
    """
    Simulates real-time traffic updates by changing edge weights.
    """
    global CURRENT_EDGE_WEIGHTS
    data = request.get_json()
    traffic_type = data.get('type')

    if traffic_type == 'heavy':
        # Simulate heavy congestion on D (Lower Parel) to Z (Thane) link
        if 'D-Z' in DEFAULT_EDGE_WEIGHTS:
            CURRENT_EDGE_WEIGHTS['D-Z'] = 30
        if 'Z-D' in DEFAULT_EDGE_WEIGHTS:
            CURRENT_EDGE_WEIGHTS['Z-D'] = 30
        if 'D-E' in DEFAULT_EDGE_WEIGHTS: # Affect nearby link D->E (BKC)
             CURRENT_EDGE_WEIGHTS['D-E'] = 20 
        
        return jsonify({"success": True, "message": "Heavy congestion simulated (Lower Parel to Thane route is blocked)."})

    elif traffic_type == 'clear':
        # Reset the specific congested links
        CURRENT_EDGE_WEIGHTS = DEFAULT_EDGE_WEIGHTS.copy()
        return jsonify({"success": True, "message": "Traffic congestion cleared."})

    elif traffic_type == 'random':
        # Randomize all weights based on default, adding up to 10 minutes of variability
        for edge, default_weight in DEFAULT_EDGE_WEIGHTS.items():
            # Randomly increase weight up to 10 minutes
            random_increase = random.uniform(0, 10)
            CURRENT_EDGE_WEIGHTS[edge] = default_weight + random_increase

        return jsonify({"success": True, "message": "All edge weights randomized to simulate variable traffic."})

    else:
        return jsonify({"success": False, "message": "Invalid traffic type."}), 400

if __name__ == '__main__':
    # You may need to change the host to '0.0.0.0' if accessing from a different machine
    app.run(debug=True, host='127.0.0.1', port=5000)