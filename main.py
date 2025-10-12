import json
from networkx.readwrite import json_graph
from sim import *
from cma_es import *
import networkx as nx
import random
from traffic_animation_pygame_ver105 import *
from map_builder_pyg import *   
#import map_builder 

# ----------------- Graph setup -----------------

G = load_city_graph("city_map.json")

# ----------------- Parameters -----------------
N_GENERATIONS = 5
POP_SIZE = 20
SIGMA0 = 0.5
SIM_TIME = 500
INITIAL_MULT = 1.0
NUM_SPAWN_LISTS = 10 # <- Here it is!

# ----------------- Lane keys -----------------
def collect_lane_keys(G):
    lane_keys = []
    for u, v in G.edges():
        lane_keys.append(f"{u}-{v}")
        lane_keys.append(f"{v}-{u}")
    return sorted(lane_keys)

lanes = collect_lane_keys(G)
print("Lanes to optimize:", lanes)

# ----------------- Spawn plan -----------------
endpoints = [node for node, attr in G.nodes(data=True) if attr.get("type") == "endpoint"]
spawn_plan = {ep: random.randint(25, 30) for ep in endpoints}
print(spawn_plan)

# Precompute deterministic spawn setups
all_spawn_lists = []
for setup_seed in range(NUM_SPAWN_LISTS):
    random.seed(setup_seed)
    spawn_list = []
    for start, n_cars in spawn_plan.items():
        for _ in range(n_cars):
            dest = random.choice([e for e in endpoints if e != start])
            spawn_list.append((start, dest))
    all_spawn_lists.append(spawn_list)

# ----------------- Wrapper for CMA-ES -----------------
def run_wrapper(params, sim_time=SIM_TIME, spawn_list=None):
    mdict = {lanes[i]: params[i] for i in range(len(lanes))}
    return run_sim(G, lane_multipliers=mdict, sim_time=sim_time, spawn_list=spawn_list)

# ----------------- Run CMA-ES -----------------
print("Starting CMA-ES optimization with fixed spawn setups...")
best_multipliers, best_score = cma_optimize(
    run_wrapper,
    lanes,
    all_spawn_lists=all_spawn_lists,
    sim_time=SIM_TIME,
    initial_value=INITIAL_MULT,
    sigma0=SIGMA0,
    popsize=POP_SIZE,
    maxiter=N_GENERATIONS
)

# ----------------- Results -----------------
lane_multiplers_optimized = {}
print("\n=== CMA-ES finished ===")
print("Best average wait:", best_score)
print("Best lane multipliers:")
for k, v in best_multipliers.items():
    lane_multiplers_optimized[k] = v

unoptimized_times = []
optimized_times = []
for i in range(5):
    unoptimized_times.append(run_sim(G,snapshots = True, snapshot_name= f"unoptimized{i}", spawn_list= spawn_list, sim_time= SIM_TIME))
    optimized_times.append(run_sim(G, lane_multipliers =  lane_multiplers_optimized, snapshots = True , snapshot_name= f"optimized{i}", spawn_list= spawn_list, sim_time= SIM_TIME))

unoptimized_index = unoptimized_times.index(max(unoptimized_times))
optimized_index = optimized_times.index(min(optimized_times))

data = json_graph.node_link_data(G)
with open("graph.json", "w") as f:
    json.dump(data, f)
with open("graph.json") as f:
    data = json.load(f)
G = json_graph.node_link_graph(data)


awu = sum(unoptimized_times)/5
awo = best_score

run_pygame_animation(G, f"unoptimized{unoptimized_index}.json", average_wait_time= max(unoptimized_times))
run_pygame_animation(G, f"optimized{optimized_index}.json", average_wait_time= min(optimized_times))


import subprocess, sys

subprocess.Popen([
    sys.executable, "end_page.py", str(awu), str(awo)
])
