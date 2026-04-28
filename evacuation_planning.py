"""
Emergency Evacuation Planning System using Maximum Flow (Edmonds-Karp Algorithm)

This system models a city as a flow network where:
- Danger zones have populations that need to evacuate
- Shelters have limited capacity to accept evacuees
- Roads connecting them have maximum flow capacity
- We compute the maximum number of people that can be safely evacuated

Algorithm: Edmonds-Karp (BFS-based Ford-Fulkerson)
- Finds augmenting paths using BFS (breadth-first search)
- Improves flow iteratively until no more augmenting paths exist
- Time complexity: O(V * E^2)
"""

import os
from collections import defaultdict, deque
from typing import Dict, List, Tuple, Set
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np


class EvacuationNetwork:
    """Represents the evacuation flow network with nodes and edges."""
    
    def __init__(self):
        self.graph = defaultdict(lambda: defaultdict(int))  # capacity graph
        self.flow = defaultdict(lambda: defaultdict(int))   # actual flow graph
        self.nodes = {}  # node metadata: type, name, population/capacity
        self.edges_list = []  # list of (u, v) edges
        self.source = 'SOURCE'
        self.sink = 'SINK'
        
    def add_node(self, node_id: str, node_type: str, name: str, value: int = 0):
        """
        Add a node to the network.
        
        Args:
            node_id: Unique identifier
            node_type: 'source', 'sink', 'danger_zone', 'shelter', 'intermediate'
            name: Human-readable name
            value: Population (danger zones) or capacity (shelters)
        """
        self.nodes[node_id] = {
            'type': node_type,
            'name': name,
            'value': value
        }
    
    def add_edge(self, u: str, v: str, capacity: int):
        """
        Add a directed edge with capacity (for max flow).
        
        Args:
            u: Source node
            v: Destination node
            capacity: Maximum flow capacity on this edge
        """
        self.graph[u][v] += capacity  # capacity from u to v
        self.graph[v][u] = 0          # no backward capacity initially (residual graph)
        self.edges_list.append((u, v))
        # Initialize flow to 0
        if self.flow[u][v] == 0:
            self.flow[u][v] = 0
        if self.flow[v][u] == 0:
            self.flow[v][u] = 0
    
    def get_capacity(self, u: str, v: str) -> int:
        """Get remaining capacity on edge (u, v)."""
        return self.graph[u][v] - self.flow[u][v] + self.flow[v][u]
    
    def get_flow(self, u: str, v: str) -> int:
        """Get actual flow on edge (u, v)."""
        return self.flow[u][v]


class EdmondsKarpSolver:
    """
    Edmonds-Karp algorithm for computing maximum flow.
    
    The algorithm repeatedly finds augmenting paths using BFS and sends flow along them.
    An augmenting path is a path from source to sink where all edges have available capacity.
    """
    
    def __init__(self, network: EvacuationNetwork):
        self.network = network
        self.augmenting_paths = []  # Store paths found during algorithm
        
    def bfs_find_path(self) -> Tuple[List[str], int]:
        """
        Find an augmenting path using BFS (breadth-first search).
        
        Returns:
            (path, bottleneck_flow): The augmenting path and its minimum capacity
            Returns ([], 0) if no path exists (max flow reached)
        """
        source = self.network.source
        sink = self.network.sink
        visited = {source}
        queue = deque([(source, [source], float('inf'))])  # (node, path, min_capacity)
        
        while queue:
            u, path, min_cap = queue.popleft()
            
            # Check all neighbors in the residual graph
            for v in self.network.graph[u]:
                # Residual capacity = capacity - flow (forward edges)
                # Or flow (backward edges, for flow cancellation)
                residual_cap = self.network.get_capacity(u, v)
                
                if v not in visited and residual_cap > 0:
                    new_path = path + [v]
                    new_min_cap = min(min_cap, residual_cap)
                    
                    if v == sink:
                        # Found augmenting path to sink
                        return new_path, new_min_cap
                    
                    visited.add(v)
                    queue.append((v, new_path, new_min_cap))
        
        return [], 0  # No augmenting path found
    
    def solve(self) -> int:
        """
        Solve the max flow problem using Edmonds-Karp algorithm.
        
        Returns:
            Maximum flow value (total people evacuated)
        """
        max_flow = 0
        iteration = 0
        
        while True:
            path, flow_value = self.bfs_find_path()
            
            if not path:
                # No augmenting path found, max flow reached
                break
            
            iteration += 1
            max_flow += flow_value
            self.augmenting_paths.append((path, flow_value))
            
            # Update flow along the path
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                self.network.flow[u][v] += flow_value
                self.network.flow[v][u] -= flow_value  # Residual edge for flow cancellation
        
        return max_flow
    
    def get_min_cut(self) -> Set[Tuple[str, str]]:
        """
        Find the minimum cut (edges saturated at maximum flow).
        
        The minimum cut separates source from sink with minimum total capacity.
        In the residual graph at max flow, it consists of all saturated forward edges
        and all reverse edges with flow.
        
        Returns:
            Set of edges (u, v) that form the minimum cut
        """
        # Find all nodes reachable from source in residual graph
        reachable = set()
        queue = deque([self.network.source])
        reachable.add(self.network.source)
        
        while queue:
            u = queue.popleft()
            for v in self.network.graph[u]:
                if v not in reachable and self.network.get_capacity(u, v) > 0:
                    reachable.add(v)
                    queue.popleft()
                    queue.append(v)
        
        # Min cut edges: from reachable to unreachable nodes
        min_cut = set()
        for u in reachable:
            for v in self.network.graph[u]:
                if v not in reachable:
                    # Edge goes from reachable to unreachable
                    min_cut.add((u, v))
        
        return min_cut


def create_sample_evacuation_network() -> EvacuationNetwork:
    """
    Create a realistic city evacuation network.
    
    Network structure:
    - 5 danger zones with populations (D1-D5)
    - 3 shelters with limited capacity (S1-S3)
    - 7 intermediate/transit zones (Z1-Z7)
    - Roads connecting them with capacity limits
    """
    network = EvacuationNetwork()
    
    # Add source and sink
    network.add_node(network.source, 'source', 'Super Source')
    network.add_node(network.sink, 'sink', 'Super Sink')
    
    # Add danger zones (populated areas)
    danger_zones = [
        ('D1', 'Downtown District', 1500),
        ('D2', 'Residential North', 2000),
        ('D3', 'Industrial Park', 800),
        ('D4', 'Residential South', 1200),
        ('D5', 'Commercial Center', 1000),
    ]
    for node_id, name, population in danger_zones:
        network.add_node(node_id, 'danger_zone', name, population)
        # Connect source to danger zone with capacity = population
        network.add_edge(network.source, node_id, population)
    
    # Add shelters (safe locations with limited capacity)
    shelters = [
        ('S1', 'East Stadium', 2500),
        ('S2', 'West Convention Center', 2000),
        ('S3', 'North Fairgrounds', 1500),
    ]
    for node_id, name, capacity in shelters:
        network.add_node(node_id, 'shelter', name, capacity)
        # Connect shelter to sink with capacity = shelter capacity
        network.add_edge(node_id, network.sink, capacity)
    
    # Add intermediate zones (transit/relay points)
    intermediate = [
        ('Z1', 'Highway Junction A', 0),
        ('Z2', 'Bridge Complex', 0),
        ('Z3', 'Central Hub', 0),
        ('Z4', 'District Gateway', 0),
        ('Z5', 'Transit Point', 0),
        ('Z6', 'Emergency Route', 0),
        ('Z7', 'Relief Center', 0),
    ]
    for node_id, name, _ in intermediate:
        network.add_node(node_id, 'intermediate', name, 0)
    
    # Add roads (edges with capacity limits based on road width/lanes)
    # Format: (from, to, capacity)
    roads = [
        # From danger zones to intermediate zones
        ('D1', 'Z1', 800),   # Downtown to Highway Junction
        ('D1', 'Z3', 600),   # Downtown to Central Hub
        ('D2', 'Z2', 1200),  # Residential North to Bridge
        ('D2', 'Z3', 700),   # Residential North to Central Hub
        ('D3', 'Z1', 500),   # Industrial to Highway Junction
        ('D3', 'Z4', 400),   # Industrial to District Gateway
        ('D4', 'Z2', 900),   # Residential South to Bridge
        ('D4', 'Z5', 700),   # Residential South to Transit Point
        ('D5', 'Z3', 600),   # Commercial to Central Hub
        ('D5', 'Z6', 500),   # Commercial to Emergency Route
        
        # Between intermediate zones (routing)
        ('Z1', 'Z3', 1000),  # Highway Junction to Central Hub
        ('Z1', 'Z4', 800),   # Highway Junction to District Gateway
        ('Z2', 'Z3', 900),   # Bridge to Central Hub
        ('Z2', 'Z5', 700),   # Bridge to Transit Point
        ('Z3', 'Z6', 1100),  # Central Hub to Emergency Route
        ('Z3', 'Z7', 950),   # Central Hub to Relief Center
        ('Z4', 'Z6', 600),   # District Gateway to Emergency Route
        ('Z5', 'Z7', 700),   # Transit Point to Relief Center
        ('Z6', 'Z7', 1200),  # Emergency Route to Relief Center
        
        # From intermediate zones to shelters
        ('Z1', 'S1', 1000),  # Highway Junction to East Stadium
        ('Z3', 'S1', 900),   # Central Hub to East Stadium
        ('Z3', 'S2', 1000),  # Central Hub to West Convention Center
        ('Z5', 'S2', 850),   # Transit Point to West Convention Center
        ('Z6', 'S2', 800),   # Emergency Route to West Convention Center
        ('Z7', 'S3', 1100),  # Relief Center to North Fairgrounds
        ('Z6', 'S3', 900),   # Emergency Route to North Fairgrounds
    ]
    
    for u, v, capacity in roads:
        network.add_edge(u, v, capacity)
    
    return network


def print_evacuation_report(network: EvacuationNetwork, solver: EdmondsKarpSolver, max_flow: int):
    """Print a detailed evacuation analysis report."""
    
    print("\n" + "="*80)
    print("EMERGENCY EVACUATION PLANNING REPORT".center(80))
    print("="*80)
    
    # Summary
    print("\n[EVACUATION SUMMARY]")
    print(f"Maximum people that can be safely evacuated: {max_flow}")
    
    total_population = sum(
        node['value'] for node in network.nodes.values()
        if node['type'] == 'danger_zone'
    )
    total_shelter_capacity = sum(
        node['value'] for node in network.nodes.values()
        if node['type'] == 'shelter'
    )
    
    print(f"Total population in danger zones: {total_population}")
    print(f"Total shelter capacity available: {total_shelter_capacity}")
    print(f"Evacuation rate: {max_flow / total_population * 100:.1f}%")
    
    # Danger zones status
    print("\n[DANGER ZONES STATUS]")
    for node_id, node in network.nodes.items():
        if node['type'] == 'danger_zone':
            # Flow into this zone from source
            population = node['value']
            outflow = sum(
                network.get_flow(node_id, v)
                for v in network.graph[node_id]
            )
            status = "✓ FULLY EVACUATED" if outflow == population else f"⚠ PARTIAL ({outflow}/{population})"
            print(f"  {node['name']:30} | Population: {population:4} | Evacuated: {outflow:4} | {status}")
    
    # Shelters status
    print("\n[SHELTERS STATUS]")
    for node_id, node in network.nodes.items():
        if node['type'] == 'shelter':
            # Flow into this shelter from all neighbors
            capacity = node['value']
            inflow = sum(
                network.get_flow(u, node_id)
                for u in network.graph
                if network.get_flow(u, node_id) > 0
            )
            status = "FULL" if inflow == capacity else "AVAILABLE"
            occupancy = inflow / capacity * 100 if capacity > 0 else 0
            print(f"  {node['name']:30} | Capacity: {capacity:4} | Current: {inflow:4} | Occupancy: {occupancy:5.1f}% | {status}")
    
    # Augmenting paths found
    print(f"\n[AUGMENTING PATHS FOUND: {len(solver.augmenting_paths)}]")
    for i, (path, flow) in enumerate(solver.augmenting_paths, 1):
        path_str = " → ".join(path)
        print(f"  Iteration {i:2}: {flow:4} people | {path_str}")
    
    # Minimum cut analysis
    min_cut = solver.get_min_cut()
    print(f"\n[MINIMUM CUT (BOTTLENECK EDGES): {len(min_cut)} edges]")
    print("These edges form the bottleneck limiting evacuation:")
    
    total_cut_capacity = 0
    for u, v in sorted(min_cut):
        capacity = network.graph[u][v]
        flow = network.get_flow(u, v)
        total_cut_capacity += capacity
        u_name = network.nodes[u]['name']
        v_name = network.nodes[v]['name']
        print(f"  {u_name:30} → {v_name:30} | Capacity: {capacity:4} | Flow: {flow:4}")
    
    print(f"\n  Total bottleneck capacity: {total_cut_capacity}")
    
    # Edge utilization
    print(f"\n[EDGE UTILIZATION]")
    print("Road usage (flow/capacity):")
    
    edges_by_utilization = []
    for u, v in network.edges_list:
        if u in [network.source] or v in [network.sink]:
            continue  # Skip source/sink edges
        
        capacity = network.graph[u][v]
        flow = network.get_flow(u, v)
        utilization = flow / capacity if capacity > 0 else 0
        
        u_name = network.nodes[u]['name']
        v_name = network.nodes[v]['name']
        edges_by_utilization.append((utilization, u_name, v_name, flow, capacity))
    
    # Sort by utilization
    edges_by_utilization.sort(reverse=True)
    for utilization, u_name, v_name, flow, capacity in edges_by_utilization[:15]:
        bar_length = int(utilization * 30)
        bar = "█" * bar_length + "░" * (30 - bar_length)
        print(f"  [{bar}] {flow:4}/{capacity:4} | {u_name:20} → {v_name:20}")
    
    print("\n" + "="*80)


def visualize_flow_network(network: EvacuationNetwork, solver: EdmondsKarpSolver, filename: str = "evacuation_network.png"):
    """Visualize the evacuation network with flow and capacity labels."""
    
    G = nx.DiGraph()
    pos = {}
    node_colors = []
    node_sizes = []
    
    # Position nodes in layers
    layers = {
        'source': [-2, 0],
        'danger_zone': [-1, np.linspace(-3, 3, 5)],
        'intermediate': [0, np.linspace(-3, 3, 7)],
        'shelter': [1, np.linspace(-1.5, 1.5, 3)],
        'sink': [2, 0]
    }
    
    layer_indices = {
        'source': [0],
        'danger_zone': list(range(5)),
        'intermediate': list(range(7)),
        'shelter': list(range(3)),
        'sink': [0]
    }
    
    # Add nodes with positions
    for node_id, node_info in network.nodes.items():
        G.add_node(node_id, **node_info)
        
        node_type = node_info['type']
        x = layers[node_type][0]
        if node_type in ['source', 'sink']:
            y = 0
        else:
            y_values = layers[node_type][1]
            idx = layer_indices[node_type].pop(0)
            y = y_values[idx]
        
        pos[node_id] = (x, y)
        
        # Color by type
        if node_type == 'danger_zone':
            node_colors.append('#FF4444')  # Red
            node_sizes.append(2000)
        elif node_type == 'shelter':
            node_colors.append('#44FF44')  # Green
            node_sizes.append(2000)
        elif node_type in ['source', 'sink']:
            node_colors.append('#4444FF')  # Blue
            node_sizes.append(3000)
        else:
            node_colors.append('#CCCCCC')  # Gray
            node_sizes.append(1500)
    
    # Add edges
    for u, v in network.edges_list:
        G.add_edge(u, v)
    
    # Create figure
    fig, ax = plt.subplots(1, 1, figsize=(16, 10))
    
    # Draw network
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, ax=ax, alpha=0.9)
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color='gray', arrows=True, 
                          arrowsize=20, arrowstyle='->', width=2, 
                          connectionstyle="arc3,rad=0.1", alpha=0.6)
    
    # Draw labels
    labels = {node_id: node['name'].split()[-1] if node['type'] != 'source' and node['type'] != 'sink' else node['type'].upper()
              for node_id, node in network.nodes.items()}
    nx.draw_networkx_labels(G, pos, labels, font_size=10, font_weight='bold', ax=ax)
    
    # Draw edge labels (flow/capacity)
    edge_labels = {}
    for u, v in network.edges_list:
        if u in [network.source] or v in [network.sink]:
            continue
        
        flow = network.get_flow(u, v)
        capacity = network.graph[u][v]
        if capacity > 0:
            edge_labels[(u, v)] = f"{flow}/{capacity}"
    
    nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=8, ax=ax)
    
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#FF4444', edgecolor='black', label='Danger Zone'),
        Patch(facecolor='#44FF44', edgecolor='black', label='Shelter'),
        Patch(facecolor='#CCCCCC', edgecolor='black', label='Intermediate Zone'),
        Patch(facecolor='#4444FF', edgecolor='black', label='Source/Sink'),
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=11, framealpha=0.9)
    
    ax.set_title("Emergency Evacuation Network - Flow Distribution\n(Edge labels: flow/capacity)", 
                fontsize=14, fontweight='bold')
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n✓ Network visualization saved to: {filename}")
    plt.close()


def visualize_min_cut(network: EvacuationNetwork, solver: EdmondsKarpSolver, filename: str = "evacuation_mincut.png"):
    """Visualize the minimum cut (bottleneck edges)."""
    
    G = nx.DiGraph()
    pos = {}
    node_colors = []
    node_sizes = []
    edge_colors = []
    edge_widths = []
    
    min_cut = solver.get_min_cut()
    
    # Position nodes in layers (same as before)
    layers = {
        'source': [-2, 0],
        'danger_zone': [-1, np.linspace(-3, 3, 5)],
        'intermediate': [0, np.linspace(-3, 3, 7)],
        'shelter': [1, np.linspace(-1.5, 1.5, 3)],
        'sink': [2, 0]
    }
    
    layer_indices = {
        'source': [0],
        'danger_zone': list(range(5)),
        'intermediate': list(range(7)),
        'shelter': list(range(3)),
        'sink': [0]
    }
    
    # Add nodes
    for node_id, node_info in network.nodes.items():
        G.add_node(node_id, **node_info)
        
        node_type = node_info['type']
        x = layers[node_type][0]
        if node_type in ['source', 'sink']:
            y = 0
        else:
            y_values = layers[node_type][1]
            idx = layer_indices[node_type].pop(0)
            y = y_values[idx]
        
        pos[node_id] = (x, y)
        
        if node_type == 'danger_zone':
            node_colors.append('#FF4444')
            node_sizes.append(2000)
        elif node_type == 'shelter':
            node_colors.append('#44FF44')
            node_sizes.append(2000)
        elif node_type in ['source', 'sink']:
            node_colors.append('#4444FF')
            node_sizes.append(3000)
        else:
            node_colors.append('#CCCCCC')
            node_sizes.append(1500)
    
    # Add edges with color based on min-cut
    for u, v in network.edges_list:
        G.add_edge(u, v)
        if (u, v) in min_cut:
            edge_colors.append('#FF0000')  # Red for bottleneck
            edge_widths.append(4)
        else:
            edge_colors.append('#CCCCCC')  # Gray for others
            edge_widths.append(1)
    
    # Create figure
    fig, ax = plt.subplots(1, 1, figsize=(16, 10))
    
    # Draw network
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, ax=ax, alpha=0.9)
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=edge_colors, edges=G.edges(),
                          width=edge_widths, arrows=True, arrowsize=20,
                          arrowstyle='->', connectionstyle="arc3,rad=0.1", alpha=0.7)
    
    # Draw labels
    labels = {node_id: node['name'].split()[-1] if node['type'] != 'source' and node['type'] != 'sink' else node['type'].upper()
              for node_id, node in network.nodes.items()}
    nx.draw_networkx_labels(G, pos, labels, font_size=10, font_weight='bold', ax=ax)
    
    # Draw edge labels for min-cut edges
    edge_labels = {}
    for u, v in min_cut:
        capacity = network.graph[u][v]
        edge_labels[(u, v)] = f"{capacity}"
    
    nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=9, font_color='red', 
                                font_weight='bold', ax=ax)
    
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#FF4444', edgecolor='black', label='Danger Zone'),
        Patch(facecolor='#44FF44', edgecolor='black', label='Shelter'),
        Patch(facecolor='#CCCCCC', edgecolor='black', label='Intermediate Zone'),
        Patch(facecolor='#4444FF', edgecolor='black', label='Source/Sink'),
        Patch(facecolor='#FF0000', edgecolor='black', label='Bottleneck (Min-Cut)'),
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=11, framealpha=0.9)
    
    ax.set_title(f"Minimum Cut (Bottleneck Edges) - {len(min_cut)} critical edges\n" +
                 "Red edges form the capacity constraint limiting evacuation",
                fontsize=14, fontweight='bold')
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✓ Min-cut visualization saved to: {filename}")
    plt.close()


def main():
    """Main execution function."""
    
    print("\n" + "="*80)
    print("EMERGENCY EVACUATION PLANNING SYSTEM".center(80))
    print("Maximum Flow Analysis using Edmonds-Karp Algorithm".center(80))
    print("="*80)
    
    # Create the evacuation network
    print("\n[Building evacuation network...]")
    network = create_sample_evacuation_network()
    print(f"  Created {len([n for n in network.nodes.values() if n['type'] == 'danger_zone'])} danger zones")
    print(f"  Created {len([n for n in network.nodes.values() if n['type'] == 'shelter'])} shelters")
    print(f"  Created {len([n for n in network.nodes.values() if n['type'] == 'intermediate'])} intermediate zones")
    print(f"  Created {len(network.edges_list)} roads with capacity constraints")
    
    # Solve using Edmonds-Karp
    print("\n[Running Edmonds-Karp algorithm...]")
    solver = EdmondsKarpSolver(network)
    max_flow = solver.solve()
    print(f"  Algorithm completed in {len(solver.augmenting_paths)} iterations")
    print(f"  Maximum flow (total evacuees): {max_flow}")
    
    # Generate report
    print_evacuation_report(network, solver, max_flow)
    
    # Create visualizations
    print("\n[Generating visualizations...]")
    visualize_flow_network(network, solver, "evacuation_network.png")
    visualize_min_cut(network, solver, "evacuation_mincut.png")
    
    print("\n" + "="*80)
    print("Analysis complete! Check the generated images for network diagrams.".center(80))
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
