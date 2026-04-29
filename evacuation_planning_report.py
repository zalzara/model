import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from datetime import datetime

# =====================================================
# EMERGENCY EVACUATION PLANNING - DETAILED REPORT
# =====================================================

# -------------------------------
# 1. Create graph
# -------------------------------
G = nx.DiGraph()

# Zones
zones = ['A', 'B', 'C', 'D', 'E', 'F']
G.add_nodes_from(zones)

# -------------------------------
# 2. Improved road network (FIXED)
# -------------------------------
roads = [
    ('A', 'B', {'capacity': 120}),
    ('A', 'C', {'capacity': 180}),   # increased
    ('B', 'D', {'capacity': 140}),   # increased
    ('C', 'D', {'capacity': 120}),   # increased
    ('C', 'E', {'capacity': 160}),
    ('D', 'E', {'capacity': 120}),
    ('D', 'F', {'capacity': 140}),   # increased
    ('E', 'F', {'capacity': 150})
]
G.add_edges_from(roads)

# -------------------------------
# 3. Define zones
# -------------------------------
danger_zones = {'A': 200, 'B': 150}
shelters = {'E': 300, 'F': 350}

# Zone descriptions for report
zone_info = {
    'A': {'type': 'DANGER', 'name': 'Downtown District', 'population': 200},
    'B': {'type': 'DANGER', 'name': 'Residential North', 'population': 150},
    'C': {'type': 'TRANSIT', 'name': 'Central Hub', 'capacity': 0},
    'D': {'type': 'TRANSIT', 'name': 'Junction Point', 'capacity': 0},
    'E': {'type': 'SHELTER', 'name': 'East Stadium', 'capacity': 300},
    'F': {'type': 'SHELTER', 'name': 'West Convention Center', 'capacity': 350},
}

# -------------------------------
# 4. Add source & sink
# -------------------------------
G.add_node('S')
G.add_node('T')

for zone, pop in danger_zones.items():
    G.add_edge('S', zone, capacity=pop)

for shelter, cap in shelters.items():
    G.add_edge(shelter, 'T', capacity=cap)

# -------------------------------
# 5. Max Flow (Edmonds-Karp)
# -------------------------------
flow_value, flow_dict = nx.maximum_flow(G, 'S', 'T')

# -------------------------------
# 6. Minimum cut (bottlenecks)
# -------------------------------
cut_value, (S_set, T_set) = nx.minimum_cut(G, 'S', 'T')

bottlenecks = []
for u, v in G.edges():
    if u in S_set and v in T_set and u != 'S' and v != 'T':
        bottlenecks.append((u, v))

# =====================================================
# GENERATE COMPREHENSIVE REPORT
# =====================================================

def generate_report():
    report = []
    report.append("=" * 80)
    report.append("EMERGENCY EVACUATION PLANNING SYSTEM - DETAILED ANALYSIS REPORT".center(80))
    report.append("=" * 80)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(80))
    report.append("=" * 80)
    
    # ========================
    # EXECUTIVE SUMMARY
    # ========================
    report.append("\n[1] EXECUTIVE SUMMARY")
    report.append("-" * 80)
    
    total_population = sum(danger_zones.values())
    total_shelter_capacity = sum(shelters.values())
    evacuated = flow_value
    stuck = total_population - evacuated
    evacuation_rate = (evacuated / total_population * 100) if total_population > 0 else 0
    shelter_utilization = (evacuated / total_shelter_capacity * 100) if total_shelter_capacity > 0 else 0
    
    report.append(f"Maximum Evacuees Successfully Rescued: {evacuated} people")
    report.append(f"Total Population at Risk:              {total_population} people")
    report.append(f"People Unable to Evacuate:             {stuck} people")
    report.append(f"")
    report.append(f"Evacuation Success Rate:               {evacuation_rate:.1f}%")
    report.append(f"Shelter Utilization Rate:              {shelter_utilization:.1f}%")
    report.append(f"Shelter Total Capacity:                {total_shelter_capacity} people")
    
    if stuck == 0:
        report.append(f"\n✓ SUCCESS: All residents can be safely evacuated!")
    else:
        report.append(f"\n⚠ WARNING: {stuck} residents cannot be evacuated with current infrastructure.")
    
    # ========================
    # DANGER ZONES ANALYSIS
    # ========================
    report.append("\n\n[2] DANGER ZONES STATUS")
    report.append("-" * 80)
    report.append(f"{'Zone':<8} {'Name':<25} {'Population':<15} {'Evacuated':<15} {'Status':<20}")
    report.append("-" * 80)
    
    for zone, pop in sorted(danger_zones.items()):
        flow_out = flow_dict.get(zone, {}).get(next(iter(flow_dict.get(zone, {}) or [None])), 0)
        # Calculate actual flow from this zone
        total_flow_out = sum(flow_dict.get(zone, {}).values())
        
        if total_flow_out == pop:
            status = "✓ FULLY EVACUATED"
        elif total_flow_out > 0:
            status = f"⚠ PARTIAL ({total_flow_out}/{pop})"
        else:
            status = "✗ NOT EVACUATED"
        
        report.append(f"{zone:<8} {zone_info[zone]['name']:<25} {pop:<15} {total_flow_out:<15} {status:<20}")
    
    # ========================
    # SHELTERS STATUS
    # ========================
    report.append("\n\n[3] SHELTERS CAPACITY & OCCUPANCY")
    report.append("-" * 80)
    report.append(f"{'Shelter':<10} {'Name':<30} {'Capacity':<12} {'Current':<12} {'Utilization':<12} {'Status':<15}")
    report.append("-" * 80)
    
    for shelter, cap in sorted(shelters.items()):
        # Calculate flow into this shelter
        inflow = sum(flow_dict.get(u, {}).get(shelter, 0) for u in G.predecessors(shelter))
        utilization = (inflow / cap * 100) if cap > 0 else 0
        
        if inflow == cap:
            status = "FULL"
        elif inflow > 0:
            status = f"PARTIAL"
        else:
            status = "EMPTY"
        
        report.append(f"{shelter:<10} {zone_info[shelter]['name']:<30} {cap:<12} {inflow:<12} {utilization:>10.1f}% {status:<15}")
    
    # ========================
    # NETWORK ROUTING ANALYSIS
    # ========================
    report.append("\n\n[4] ROAD NETWORK FLOW ANALYSIS")
    report.append("-" * 80)
    report.append(f"{'Route':<20} {'Flow':<10} {'Capacity':<12} {'Utilization':<15} {'Status':<20}")
    report.append("-" * 80)
    
    # Collect all road flows
    road_flows = []
    for u, v in G.edges():
        if u not in ['S', 'T'] and v not in ['S', 'T']:  # Skip source/sink edges
            flow = flow_dict.get(u, {}).get(v, 0)
            cap = G[u][v]['capacity']
            utilization = (flow / cap * 100) if cap > 0 else 0
            
            if cap > 0:
                road_flows.append({
                    'route': f"{u} → {v}",
                    'flow': flow,
                    'capacity': cap,
                    'utilization': utilization,
                    'is_bottleneck': (u, v) in bottlenecks
                })
    
    # Sort by utilization (descending)
    road_flows.sort(key=lambda x: x['utilization'], reverse=True)
    
    for road in road_flows:
        if road['utilization'] == 100:
            status = "🔴 SATURATED (Bottleneck)"
        elif road['utilization'] >= 75:
            status = "🟠 CONGESTED"
        elif road['utilization'] > 0:
            status = "🟢 ACTIVE"
        else:
            status = "⚪ UNUSED"
        
        report.append(f"{road['route']:<20} {road['flow']:<10} {road['capacity']:<12} {road['utilization']:>10.1f}% {status:<20}")
    
    # ========================
    # BOTTLENECK ANALYSIS (MINIMUM CUT)
    # ========================
    report.append("\n\n[5] BOTTLENECK ANALYSIS (MINIMUM CUT)")
    report.append("-" * 80)
    
    if bottlenecks:
        report.append(f"Found {len(bottlenecks)} critical bottleneck edge(s):")
        report.append(f"{'Edge':<20} {'Capacity':<12} {'Current Flow':<15} {'Impact':<30}")
        report.append("-" * 80)
        
        total_bottleneck_capacity = 0
        for u, v in sorted(bottlenecks):
            cap = G[u][v]['capacity']
            flow = flow_dict.get(u, {}).get(v, 0)
            total_bottleneck_capacity += cap
            report.append(f"{u} → {v:<15} {cap:<12} {flow:<15} CRITICAL - Limits evacuation")
        
        report.append("-" * 80)
        report.append(f"Total Bottleneck Capacity: {total_bottleneck_capacity} people/unit")
        report.append(f"\n💡 INSIGHT: These {len(bottlenecks)} edge(s) form the minimum cut.")
        report.append(f"   Expanding these roads would increase evacuation capacity.")
    else:
        report.append("No critical bottlenecks detected. Network has good redundancy.")
    
    # ========================
    # EVACUATION PATHS
    # ========================
    report.append("\n\n[6] AVAILABLE EVACUATION ROUTES")
    report.append("-" * 80)
    
    # Find all paths from danger zones to shelters
    all_paths = {}
    for danger in danger_zones:
        for shelter in shelters:
            try:
                paths = list(nx.all_simple_paths(G, danger, shelter))
                if paths:
                    all_paths[f"{danger}→{shelter}"] = len(paths)
            except nx.NetworkXNoPath:
                pass
    
    report.append(f"Number of alternative evacuation routes available:")
    for route, num_paths in sorted(all_paths.items()):
        report.append(f"  {route}: {num_paths} possible route(s)")
    
    # ========================
    # RECOMMENDATIONS
    # ========================
    report.append("\n\n[7] STRATEGIC RECOMMENDATIONS")
    report.append("-" * 80)
    
    recommendations = []
    
    if stuck > 0:
        recommendations.append(f"🔴 CRITICAL: Increase shelter capacity by at least {stuck} people")
        recommendations.append(f"            OR expand road network capacity")
    
    if bottlenecks:
        for u, v in bottlenecks:
            cap = G[u][v]['capacity']
            recommendations.append(f"🔴 URGENT: Expand road {u}→{v} (current capacity: {cap})")
    
    # Find underutilized shelters
    for shelter, cap in shelters.items():
        inflow = sum(flow_dict.get(u, {}).get(shelter, 0) for u in G.predecessors(shelter))
        if inflow < cap * 0.5:
            recommendations.append(f"🟡 INFO: {zone_info[shelter]['name']} is only {inflow/cap*100:.0f}% utilized")
    
    # Find isolated zones
    for zone in danger_zones:
        total_flow = sum(flow_dict.get(zone, {}).values())
        if total_flow < danger_zones[zone] * 0.5:
            recommendations.append(f"🟡 WARNING: {zone_info[zone]['name']} evacuation is {total_flow/danger_zones[zone]*100:.0f}% complete")
    
    if not recommendations:
        recommendations.append("✓ Network is operating efficiently within current constraints.")
    
    for i, rec in enumerate(recommendations, 1):
        report.append(f"\n{i}. {rec}")
    
    # ========================
    # SUMMARY STATISTICS
    # ========================
    report.append("\n\n[8] QUICK STATISTICS")
    report.append("-" * 80)
    report.append(f"Total Nodes:                           {len(G.nodes())} (zones + source + sink)")
    report.append(f"Total Edges:                           {len(G.edges())} (roads + supply + demand)")
    report.append(f"Maximum Flow Value:                    {flow_value} people")
    report.append(f"Minimum Cut Value:                     {cut_value}")
    report.append(f"Number of Bottleneck Edges:            {len(bottlenecks)}")
    report.append(f"Network Redundancy:                    {'HIGH' if len(all_paths) > 2*len(danger_zones) else 'MEDIUM' if len(all_paths) > len(danger_zones) else 'LOW'}")
    
    # ========================
    # DETAILED FLOW BREAKDOWN
    # ========================
    report.append("\n\n[9] DETAILED FLOW BREAKDOWN (ALL EDGES)")
    report.append("-" * 80)
    report.append(f"{'Source':<8} {'Destination':<12} {'Flow':<10} {'Capacity':<12} {'Type':<20}")
    report.append("-" * 80)
    
    for u, v in sorted(G.edges()):
        flow = flow_dict.get(u, {}).get(v, 0)
        cap = G[u][v]['capacity']
        
        if u == 'S':
            edge_type = "SUPPLY (Danger Zone)"
        elif v == 'T':
            edge_type = "DEMAND (Shelter)"
        else:
            edge_type = "ROAD"
        
        report.append(f"{u:<8} {v:<12} {flow:<10} {cap:<12} {edge_type:<20}")
    
    report.append("\n" + "=" * 80)
    report.append("END OF REPORT".center(80))
    report.append("=" * 80)
    
    return "\n".join(report)

# Print the report
report_text = generate_report()
print(report_text)

# Save report to file
with open('evacuation_report.txt', 'w') as f:
    f.write(report_text)
print("\n✓ Report saved to: evacuation_report.txt")

# =====================================================
# VISUALIZATION
# =====================================================

viz = nx.DiGraph()

for u, v in G.edges():
    viz.add_edge(
        u, v,
        flow=flow_dict.get(u, {}).get(v, 0),
        capacity=G[u][v]['capacity']
    )

# Layout
pos = {
    'S': (0, 2),
    'A': (2, 3), 'B': (2, 1),
    'C': (4, 3), 'D': (4, 1),
    'E': (6, 3), 'F': (6, 1),
    'T': (8, 2)
}

# Node colors
node_colors = []
for n in viz.nodes():
    if n == 'S':
        node_colors.append('#E74C3C')
    elif n == 'T':
        node_colors.append('#2ECC71')
    elif n in danger_zones:
        node_colors.append('#E67E22')
    elif n in shelters:
        node_colors.append('#3498DB')
    else:
        node_colors.append('#95A5A6')

# Labels
labels = {
    'S': 'Source',
    'T': 'Sink',
    'A': 'A (200)',
    'B': 'B (150)',
    'C': 'C',
    'D': 'D',
    'E': 'E (300)',
    'F': 'F (350)'
}

# Edge labels and colors
edge_labels = {}
edge_colors = []

for u, v, data in viz.edges(data=True):
    f = data['flow']
    c = data['capacity']
    edge_labels[(u, v)] = f"{f}/{c}"

    if (u, v) in bottlenecks:
        edge_colors.append('#E74C3C')
    elif f > 0:
        edge_colors.append('#2ECC71')
    else:
        edge_colors.append('#BDC3C7')

# Draw
fig, ax = plt.subplots(figsize=(14, 7))
ax.set_facecolor('#F8F9FA')

nx.draw_networkx_nodes(viz, pos, node_color=node_colors, node_size=1300, ax=ax)
nx.draw_networkx_labels(viz, pos, labels=labels, font_weight='bold', ax=ax)
nx.draw_networkx_edges(viz, pos, edge_color=edge_colors, arrows=True, width=2.5, ax=ax, 
                       connectionstyle="arc3,rad=0.1", arrowsize=20)
nx.draw_networkx_edge_labels(viz, pos, edge_labels=edge_labels, ax=ax)

# Legend
legend = [
    mpatches.Patch(color='#E74C3C', label='Source / Bottleneck'),
    mpatches.Patch(color='#E67E22', label='Danger Zones'),
    mpatches.Patch(color='#3498DB', label='Shelters'),
    mpatches.Patch(color='#2ECC71', label='Active Flow'),
    mpatches.Patch(color='#BDC3C7', label='Unused Edge'),
]
ax.legend(handles=legend, loc='upper left', fontsize=11, framealpha=0.95)

ax.set_title(f"Evacuation Network - Maximum Flow Analysis\nMax Flow = {flow_value} people | Min Cut = {cut_value} | Bottlenecks = {len(bottlenecks)}", 
             fontweight='bold', fontsize=14, pad=20)

ax.axis('off')
plt.tight_layout()
plt.savefig('evacuation_network_visualization.png', dpi=300, bbox_inches='tight', facecolor='#F8F9FA')
print("✓ Visualization saved to: evacuation_network_visualization.png")
plt.show()
