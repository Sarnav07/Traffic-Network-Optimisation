import pygame
import json
import networkx as nx
import numpy as np
import random

# ---------------------------
# CONFIG
# ---------------------------
WIDTH, HEIGHT = 1100, 880
MAX_LANE_SLOTS = 30
INTERP_STEPS = 10  # Steps between snapshots
FPS = 40          # Slower animation
NODE_RADIUS = 15
CAR_RADIUS = 8

# ---------------------------
# LAYOUT
# ---------------------------
def generate_city_layout_two_lanes(G, lane_offset=10, seed = 42):
    pos = nx.spring_layout(G, seed=seed, scale=400, center=(WIDTH//2, HEIGHT//2))
    lanes = []
    for u, v in G.edges():
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        dx, dy = x2 - x1, y2 - y1
        length = np.sqrt(dx**2 + dy**2)
        perp_x, perp_y = -dy/length, dx/length

        lanes.append({'start': (x1 + perp_x*lane_offset, y1 + perp_y*lane_offset),
                      'end': (x2 + perp_x*lane_offset, y2 + perp_y*lane_offset),
                      'dir': f"{u}-{v}"})
        lanes.append({'start': (x2 - perp_x*lane_offset, y2 - perp_y*lane_offset),
                      'end': (x1 - perp_x*lane_offset, y1 - perp_y*lane_offset),
                      'dir': f"{v}-{u}"})
    return pos, lanes

# ---------------------------
# INTERPOLATION
# ---------------------------
def interpolate_positions(snapshots, lane_dict):
    interp_frames = []
    for i in range(len(snapshots)-1):
        curr_snap = {car['id']: get_car_pos(car, lane_dict) for car in snapshots[i]}
        next_snap = {car['id']: get_car_pos(car, lane_dict) for car in snapshots[i+1]}

        for step in range(INTERP_STEPS):
            alpha = step / INTERP_STEPS
            frame_positions = {}
            for cid in curr_snap:
                if curr_snap[cid] is not None and next_snap.get(cid) is not None:
                    frame_positions[cid] = (1-alpha)*curr_snap[cid] + alpha*next_snap[cid]
            interp_frames.append(frame_positions)
    return interp_frames

def get_car_pos(car, lane_dict):
    lane_name = car['lane']
    queue_index = car['queue_index']
    if lane_name not in lane_dict:
        return None
    lane = lane_dict[lane_name]
    t = (queue_index + 0.5)/MAX_LANE_SLOTS
    x = lane['end'][0]*(1-t) + lane['start'][0]*t
    y = lane['end'][1]*(1-t) + lane['start'][1]*t
    return np.array([x, y])

# ---------------------------
# MAIN ANIMATION
# ---------------------------


def run_pygame_animation(G, json_file, average_wait_time = 0,seed = 42):
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    running = True
    animation_done = False

    # --- Load this once (outside your main loop) ---
    lane_img = pygame.image.load("lane2.jpg").convert_alpha()
    lane_img = pygame.transform.scale(lane_img, (15, 22))  # width and thickness of one tile
    img_length = lane_img.get_width()

    car_img = pygame.image.load("car.png").convert_alpha()
    car_img = pygame.transform.scale(car_img, (CAR_RADIUS*3, CAR_RADIUS*3))  # roughly same size as dot
    

    # Load JSON
    with open(json_file, 'r') as f:
        data = json.load(f)
    snapshots_cars = [frame[1]['cars'] for frame in data]

    pos, lanes = generate_city_layout_two_lanes(G, seed = seed)
    lane_dict = {lane['dir']: lane for lane in lanes}

    interp_frames = interpolate_positions(snapshots_cars, lane_dict)

    # Node colors
    node_colors = {}  # Only for endpoint nodes
    for n, d in G.nodes(data=True):
        if d.get("type") == "endpoint":
            node_colors[n] = (random.randint(80,255), random.randint(80,255), random.randint(80,255))

    # Prepare node lists
    intersection_nodes = [n for n, d in G.nodes(data=True) if d.get('type')=='intersection']
    endpoint_nodes = [n for n, d in G.nodes(data=True) if d.get('type')=='endpoint']

    snapshots_lights = [frame[1]['lights'] for frame in data]

    font = pygame.font.SysFont(None, 20)
    frame_idx = 0
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((30, 30, 30))

        # Determine the current lights snapshot
        lights_snap = snapshots_lights[min(frame_idx // INTERP_STEPS, len(snapshots_lights)-1)]

        # Draw lanes with light-based colors
        for lane in lanes:
            u, v = lane['dir'].split('-')
            start_x, start_y = lane['start']
            end_x, end_y = lane['end']

            # Compute geometry
            dx = end_x - start_x
            dy = end_y - start_y
            lane_length = np.hypot(dx, dy)
            num_tiles = int(lane_length // img_length) + 1
            unit_vec = (dx / lane_length, dy / lane_length)
            
            # Determine lane color tint
            tinted_img = lane_img.copy()
            color = (100, 100, 100)  # default gray
            if v in lights_snap and lane['dir'] in lights_snap[v]:
                if lights_snap[v][lane['dir']] == "GREEN":
                    color = (0, 200, 0)
            
            # Apply tint
            tinted_img.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MULT)
            
            # Compute rotation
            angle = -np.degrees(np.arctan2(dy, dx)) - 90  # adjust 90° if sideways
            rotated_img = pygame.transform.rotate(tinted_img, angle)

            # Draw tiled images along the lane
            for i in range(num_tiles):
                pos_x = start_x + unit_vec[0] * i * img_length
                pos_y = start_y + unit_vec[1] * i * img_length
                rect = rotated_img.get_rect(center=(pos_x, pos_y))
                screen.blit(rotated_img, rect.topleft)


        # Draw nodes
        for n in intersection_nodes:
            pygame.draw.circle(screen, (152,220,50), pos[n], NODE_RADIUS)
            label = font.render(n, True, (255,255,255))
            screen.blit(label, (pos[n][0]+NODE_RADIUS, pos[n][1]-NODE_RADIUS))
        for n in endpoint_nodes:
            pygame.draw.circle(screen, node_colors[n], pos[n], NODE_RADIUS)
            label = font.render(n, True, (255,255,255))
            screen.blit(label, (pos[n][0]+NODE_RADIUS, pos[n][1]-NODE_RADIUS))

        # Draw cars using last_lane destination for color
        frame_positions = interp_frames[frame_idx]
        snap_idx = min(frame_idx // INTERP_STEPS, len(snapshots_cars) - 1)
        current_snapshot_cars = snapshots_cars[snap_idx]

        for cid, pos_arr in frame_positions.items():
            car_obj = next((c for c in current_snapshot_cars if c['id'] == cid), None)
            if car_obj:
                last_lane = car_obj.get("last_lane", car_obj['lane'])
                dest_node = last_lane.split("-")[1]
                color = node_colors.get(dest_node, (255, 255, 255))
                lane_name = car_obj['lane']
                lane = lane_dict.get(lane_name)
            else:
                color = (255, 255, 255)
                lane = None

            if lane is not None:
                # Calculate direction of lane
                dx = lane['end'][0] - lane['start'][0]
                dy = lane['end'][1] - lane['start'][1]
                angle = -np.degrees(np.arctan2(dy, dx))  # Pygame y-axis is downwards

                # Tint car image
                tinted_car = car_img.copy()
                tinted_car.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MULT)

                # Rotate image
                rotated_car = pygame.transform.rotate(tinted_car, angle)

                # Draw image centered on car position
                rect = rotated_car.get_rect(center=pos_arr.astype(int))
                screen.blit(rotated_car, rect.topleft)
            else:
                # fallback: draw circle
                pygame.draw.circle(screen, color, pos_arr.astype(int), CAR_RADIUS)


        # Clock
        current_snapshot = frame_idx // INTERP_STEPS
        time_counter = font.render(f"{current_snapshot}", True , (255, 255, 255))
        screen.blit(time_counter, (50,50))

        # Check if all cars have reached home
        snap_idx = min(frame_idx // INTERP_STEPS, len(snapshots_cars) - 1)
        current_cars = snapshots_cars[snap_idx]
        all_home = all(
            car['lane'].split('-')[1] in [n for n,d in G.nodes(data=True) if d.get('type')=='endpoint']
            for car in current_cars
        )

        if not all_home:
            frame_idx += 1  # increment normally

        # Draw "Simulation Complete" message if done
        if all_home:
            done_text = font.render(f"Simulation Complete : average time ={average_wait_time}", True, (255, 255, 0))
            text_rect = done_text.get_rect(center=(WIDTH//2, HEIGHT-30))
            screen.blit(done_text, text_rect)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

# ---------------------------
# EXAMPLE USAGE
# ---------------------------

if __name__ == "__main__":
    G = nx.Graph()
    for n in ["T1","T2","T3","T4"]:
        G.add_node(n, type="intersection")
    for n in ["A","B","C","D","E"]:
        G.add_node(n, type="endpoint")
    G.add_edges_from([
        ("A","T1"), ("T1","T3"), ("T1","T2"),
        ("B","T1"), ("T2","T3"), ("T3","C"),
        ("T2","T4"), ("E","T4"), ("D","T4")
    ])
    run_pygame_animation(G, "snapshots_20251010_170645.json", average_wait_time= 500)