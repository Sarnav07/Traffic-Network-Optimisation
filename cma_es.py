import numpy as np
import cma
import csv
import os

def cma_optimize(run_func, lane_keys, all_spawn_lists,
                 sim_time=1000, initial_value=1.0,
                 sigma0=0.5, popsize=None, maxiter=40,
                 log_file="results_log.csv"):

    n_params = len(lane_keys)
    x0 = [initial_value] * n_params

    if popsize is None:
        popsize = min(4 + int(3 * np.log(n_params)), 20)

    # Reset log
    if os.path.exists(log_file):
        os.remove(log_file)
    with open(log_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["generation", "mean_wait"] + lane_keys)

    def objective(params):
        # Clip lane multipliers
        params = np.clip(params, 0.1, 5.0)
        scores = []
        for spawn_list in all_spawn_lists:
            # Call wrapper with single positional argument
            avg_wait = run_func(params, spawn_list=spawn_list, sim_time=sim_time)
            scores.append(avg_wait)
        return np.mean(scores)

    es = cma.CMAEvolutionStrategy(x0, sigma0, {
        'popsize': popsize,
        'bounds': [0.1, 5.0],
        'verb_disp': 1
    })

    gen = 0
    baseline_done = False

    while not es.stop() and gen < maxiter:
        gen += 1
        if not baseline_done:
            solutions = [x0]  # First generation all ones
            baseline_done = True
            print("\n🚦 Baseline test (all multipliers = 1)...")
        else:
            solutions = es.ask()

        values = [objective(x) for x in solutions]
        mean_wait = np.mean(values)

        # Log results
        with open(log_file, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([gen, mean_wait] + list(solutions[0]))

        if baseline_done and gen > 1:
            es.tell(solutions, values)
            es.disp()

        print(f"[Gen {gen}] Mean wait = {mean_wait:.3f}")

    result = es.result
    best_theta = result.xbest
    best_score = result.fbest
    best_dict = {lane_keys[i]: best_theta[i] for i in range(n_params)}

    print(f"\n✅ Optimization complete. Log saved to {log_file}")
    return best_dict, best_score

