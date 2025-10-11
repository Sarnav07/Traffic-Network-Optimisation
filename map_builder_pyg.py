
import pygame
import networkx as nx
import json
import string

pygame.init()

# --- Display settings ---
WIDTH, HEIGHT = 900, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Interactive City Map Builder")

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)
GREEN = (50, 200, 50)
RED = (255, 80, 80)
BLUE = (80, 150, 255)

# --- Fonts ---
FONT = pygame.font.SysFont("Arial", 18)

# --- Graph data ---
G = nx.Graph()
node_positions = {}
endpoint_labels = list(string.ascii_uppercase)
intersection_count = 1
dragging_from = None
drag_line = None
node_radius = 12

# --- Utility functions ---
def distance(p1, p2):
    return ((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)**0.5

def line_intersection(p1, p2, p3, p4):
    """Return intersection point if lines (p1,p2) and (p3,p4) cross."""
    x1, y1, x2, y2 = *p1, *p2
    x3, y3, x4, y4 = *p3, *p4
    denom = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
    if denom == 0:
        return None
    px = ((x1*y2 - y1*x2)*(x3-x4) - (x1-x2)*(x3*y4 - y3*x4)) / denom
    py = ((x1*y2 - y1*x2)*(y3-y4) - (y1-y2)*(x3*y4 - y3*x4)) / denom
    # Check if intersection lies within both segments
    if (min(x1, x2) <= px <= max(x1, x2) and 
        min(y1, y2) <= py <= max(y1, y2) and
        min(x3, x4) <= px <= max(x3, x4) and 
        min(y3, y4) <= py <= max(y3, y4)):
        return (px, py)
    return None

def get_node_at_pos(pos):
    for n, (x, y) in node_positions.items():
        if distance(pos, (x, y)) < node_radius + 3:
            return n
    return None

def add_node(pos):
    global intersection_count
    # Assign endpoint label
    label = endpoint_labels.pop(0) if endpoint_labels else f"E{len(G.nodes())}"
    G.add_node(label, type="endpoint")
    node_positions[label] = pos
    return label

def delete_node(node):
    if node in G:
        G.remove_node(node)
        node_positions.pop(node, None)

def add_edge(n1, n2):
    if n1 == n2 or G.has_edge(n1, n2):
        return
    G.add_edge(n1, n2)
    check_intersections()

def check_intersections():
    """If two edges cross, create a new intersection node at the crossing."""
    global intersection_count
    edges = list(G.edges())
    for i, (a1, b1) in enumerate(edges):
        p1, p2 = node_positions[a1], node_positions[b1]
        for j, (a2, b2) in enumerate(edges):
            if i >= j:
                continue
            if len({a1, b1, a2, b2}) < 4:
                continue
            p3, p4 = node_positions[a2], node_positions[b2]
            intersect = line_intersection(p1, p2, p3, p4)
            if intersect:
                label = f"T{intersection_count}"
                intersection_count += 1
                G.add_node(label, type="intersection")
                node_positions[label] = intersect
                # Replace edges with splits
                G.remove_edge(a1, b1)
                G.remove_edge(a2, b2)
                G.add_edges_from([(a1, label), (b1, label), (a2, label), (b2, label)])
                return check_intersections()  # Re-run to handle cascades

def auto_label_intersections():
    for node in G.nodes():
        deg = len(list(G.neighbors(node)))
        G.nodes[node]["type"] = "intersection" if deg >= 2 else "endpoint"


def draw_instructions(screen):
    instructions = [
        "Left click to place a node",
        "Click and drag to make roads",
        "Press S before closing the window to continue",
        "Double click on a node to remove",
        "Cars only spawn at the endpoints/green nodes",
        "Make sure to have sufficient(>2) endpoints"
    ]
    padding = 10
    line_height = 22
    box_width = 400
    box_height = line_height * len(instructions) + padding * 2
    x, y = 10, HEIGHT - box_height - 10  # bottom-left corner

    # semi-transparent background
    s = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
    s.fill((30, 30, 30, 180))
    screen.blit(s, (x, y))

    for i, text in enumerate(instructions):
        txt = FONT.render(text, True, WHITE)
        screen.blit(txt, (x + padding, y + padding + i * line_height))


# --- Main loop ---
running = True
clock = pygame.time.Clock()
DOUBLE_CLICK_TIME = 300
last_click_time = 0
last_click_node = None

while running:
    SCREEN.fill(WHITE)

    # Draw edges
    for a, b in G.edges():
        pygame.draw.line(SCREEN, GRAY, node_positions[a], node_positions[b], 4)

    # Draw drag line
    if drag_line:
        pygame.draw.line(SCREEN, BLUE, drag_line[0], drag_line[1], 2)

    # Draw nodes
    auto_label_intersections()
    for node, (x, y) in node_positions.items():
        color = RED if G.nodes[node]["type"] == "intersection" else GREEN
        pygame.draw.circle(SCREEN, color, (int(x), int(y)), node_radius)
        label = FONT.render(node, True, BLACK)
        SCREEN.blit(label, (x + 10, y - 10))

    draw_instructions(SCREEN)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            clicked_node = get_node_at_pos(pos)

            # --- Double-click detection ---
            now = pygame.time.get_ticks()
            if clicked_node == last_click_node and now - last_click_time < DOUBLE_CLICK_TIME:
                delete_node(clicked_node)
                last_click_time = 0
                last_click_node = None
                continue
            last_click_time = now
            last_click_node = clicked_node

            if clicked_node:
                dragging_from = clicked_node
                drag_line = (node_positions[clicked_node], pos)
            else:
                add_node(pos)

        elif event.type == pygame.MOUSEMOTION:
            if dragging_from:
                drag_line = (node_positions[dragging_from], pygame.mouse.get_pos())

        elif event.type == pygame.MOUSEBUTTONUP:
            if dragging_from:
                target = get_node_at_pos(pygame.mouse.get_pos())
                if target and target != dragging_from:
                    add_edge(dragging_from, target)
                drag_line = None
                dragging_from = None

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_s:
            data = {"nodes": {}, "edges": []}
            for n, attrs in G.nodes(data=True):
                data["nodes"][n] = {"type": attrs["type"], "pos": node_positions[n]}
            data["edges"] = list(G.edges())
            with open("city_map.json", "w") as f:
                json.dump(data, f, indent=2)
            print("✅ City map saved as city_map.json")

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

def load_city_graph(filename="city_map.json"):
    """Load graph data from map builder JSON file."""
    with open(filename, "r") as f:
        data = json.load(f)

    G = nx.Graph()

    # Add nodes with attributes
    for node_id, node_data in data["nodes"].items():
        G.add_node(node_id, type=node_data["type"])

    # Add edges (roads)
    for edge in data["edges"]:
        G.add_edge(edge[0], edge[1])

    return G


G = load_city_graph("city_map.json")



import subprocess, sys

# Launch ML training window after map creation
subprocess.Popen([sys.executable, "mlwindow.py"])
