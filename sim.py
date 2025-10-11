import numpy as np
import random
import json
import simpy
import networkx as nx
from collections import deque
import time
import matplotlib.pyplot as plt
import cma
import csv
import os


# -------------------------
# Simulation classes
# -------------------------
class Car:
    def __init__(self, env, car_id, path, lane_queues, lane_to_intersection):
        self.env = env
        self.id = car_id
        self.path = path
        self.current_index = 0
        self.finished = False
        self.lane_queues = lane_queues
        self.total_wait_time = 0
        self.leave_time = env.now
        self.lane_to_intersection = lane_to_intersection

    def run(self):
        while self.current_index < len(self.path):
            lane_id = self.path[self.current_index]
            lane_queue = self.lane_queues[lane_id]

            lane_queue.append(self)

            while lane_queue[0] != self:
                yield self.env.timeout(1)

            yield self.env.timeout(1)

            if self.current_index != len(self.path) - 1 and lane_id in self.lane_to_intersection:
                intersection = self.lane_to_intersection[lane_id]
                while not intersection.is_light_green(lane_id):
                    yield self.env.timeout(1)

            yield self.env.timeout(1)

            lane_queue.popleft()
            self.current_index += 1
            self.total_wait_time = self.env.now - self.leave_time

        self.finished = True


class Intersection:
    def __init__(self, env, name, incoming_lanes, lane_multipliers, default_green=5):
        self.env = env
        self.name = name
        self.incoming_lanes = incoming_lanes
        self.state = {lane: "RED" for lane in incoming_lanes}
        self.lane_multipliers = {lane: lane_multipliers.get(lane, 1.0) for lane in incoming_lanes}
        self.action = env.process(self.run())

    def run(self, min_green_time=5):
        lane_weights = {lane: len(queue) * self.lane_multipliers[lane] for lane, queue in self.incoming_lanes.items()}
        current_green = max(lane_weights, key=lane_weights.get)
        green_timer = 0

        for lane in self.state:
            self.state[lane] = "GREEN" if lane == current_green else "RED"

        while True:
            yield self.env.timeout(1)
            green_timer += 1

            lane_weights = {lane: len(queue) * self.lane_multipliers[lane] for lane, queue in self.incoming_lanes.items()}
            next_green = max(lane_weights, key=lane_weights.get)

            if green_timer >= min_green_time and next_green != current_green:
                current_green = next_green
                green_timer = 0

            for lane in self.state:
                self.state[lane] = "GREEN" if lane == current_green else "RED"

    def is_light_green(self, lane_id):
        return self.state.get(lane_id) == "GREEN"


class VisualizerLink:
        def __init__(self, cars, intersections):
            """
            cars: list of Car objects from simulation
            intersections: list of Intersection objects from simulation
            """
            self.cars = cars
            self.intersections = intersections
            

        def generate_snapshot(self):
            snapshot = {"cars": [], "lights": {}}
            # Cars
            for car in self.cars:
                if car.finished:
                    continue
                lane_id = car.path[car.current_index]
                lane_queue = car.lane_queues[lane_id]
                index_in_lane = list(lane_queue).index(car) if car in lane_queue else 0
                snapshot["cars"].append({"id": car.id, "lane": car.path[car.current_index],"last_lane" : car.path[-1],"queue_index" : index_in_lane})

            # Intersections
            for inter in self.intersections:
                snapshot["lights"][inter.name] = inter.state.copy()

            return snapshot
        
def snapshot_process(env, link, snapshots, interval=1):
    while True:
        snapshot = link.generate_snapshot()
        snapshots.append((env.now, snapshot))  # store with current simulation time
        yield env.timeout(interval)  # wait `interval` simulation units before next snapshot

def run_sim(graph,lane_multipliers=None, sim_time=1000, seed=None,
            spawn_plan=None, spawn_list=None, verbose=False, snapshots = False , snapshot_name = None):
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    # Build topology
    G = graph
    endpoints = [n for n, d in G.nodes(data=True) if d['type'] == 'endpoint']

    # Precompute paths
    paths = {}
    for s in endpoints:
        for t in endpoints:
            if s == t:
                continue
            node_path = nx.shortest_path(G, s, t)
            lane_path = [f"{node_path[i]}-{node_path[i+1]}" for i in range(len(node_path) - 1)]
            paths[(s, t)] = lane_path

    lane_queues = {}
    for u, v in G.edges():
        lane_queues[f"{u}-{v}"] = deque()
        lane_queues[f"{v}-{u}"] = deque()

    lane_multipliers = lane_multipliers or {}
    lane_mults = {lane: 1.0 for lane in lane_queues}
    for k, v in lane_multipliers.items():
        if k in lane_mults:
            lane_mults[k] = float(v)

    intersection_nodes = [n for n, d in G.nodes(data=True) if d['type'] == 'intersection']
    incoming = {name: {} for name in intersection_nodes}
    for name in intersection_nodes:
        for nb in G.neighbors(name):
            ln = f"{nb}-{name}"
            incoming[name][ln] = lane_queues[ln]

    env = simpy.Environment()
    intersections = {}
    for name in intersection_nodes:
        intersections[name] = Intersection(env, name, incoming[name], lane_mults)

    lane_to_inter = {}
    for name, lanes in incoming.items():
        for lane in lanes:
            lane_to_inter[lane] = intersections[name]

    cars = []
    counter = 0
    if spawn_list is not None:
        for (start, dest) in spawn_list:
            path = paths[(start, dest)]
            car = Car(env, f"Car{counter}", path, lane_queues, lane_to_inter)
            cars.append(car)
            env.process(car.run())
            counter += 1
    else:
        if spawn_plan is None:
            spawn_plan = {"A": 12, "B": 14, "C": 12, "D": 15, "E": 13}
        for start, n_cars in spawn_plan.items():
            for i in range(n_cars):
                dest = random.choice([e for e in endpoints if e != start])
                path = paths[(start, dest)]
                car = Car(env, f"Car{counter}", path, lane_queues, lane_to_inter)
                cars.append(car)
                env.process(car.run())
                counter += 1

    #integrate the snapshot system
    snapshot_data = []
    if snapshots:
        link = VisualizerLink(cars, list(intersections.values()))
        env.process(snapshot_process(env, link, snapshot_data, interval=1))

    env.run(until=sim_time)

    if snapshots:
        if snapshot_name == None:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"snapshots_{timestamp}.json"
            with open(filename, "w") as f:
                json.dump(snapshot_data, f, indent=2)
            print(f"[✔] Snapshots saved to {filename}")
        else:
            filename = f"{snapshot_name}.json"
            with open(filename, "w") as f:
                json.dump(snapshot_data, f, indent=2)
            print(f"[✔] Snapshots saved to {filename}")

    total = sum(getattr(car, "total_wait_time", sim_time) for car in cars)
    avg_wait = total / len(cars) if cars else float("inf")
    return avg_wait







G = nx.Graph()
for n in ["T1", "T2", "T3", "T4"]:
    G.add_node(n, type="intersection")
for n in ["A", "B", "C", "D", "E"]:
    G.add_node(n, type="endpoint")
G.add_edges_from([
    ("A", "T1"), ("T1", "T3"), ("T1", "T2"),
    ("B", "T1"), ("T2", "T3"), ("T3", "C"),
    ("T2", "T4"), ("E", "T4"), ("D", "T4")
])


print(run_sim(G, seed = 42, snapshots=True))
