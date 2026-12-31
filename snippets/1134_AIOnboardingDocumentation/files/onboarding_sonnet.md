# DACE onboarding

## 1. What the system does

DACE (Decentralized Auction-based Coordinated Exploration) lets a team of ground robots map an unknown building with no central coordinator. Each robot builds a map, finds **frontiers** (the edges between known free space and unknown space), scores them, and takes part in short auction rounds with its teammates. Every robot evaluates the bids with the same rules, so there is no auctioneer. A robot also marks the area around its current target with a **claim**, which pushes teammates towards other rooms.

It runs on ROS 2 Kilted with Nav2, Gazebo Ionic and Zenoh (`rmw_zenoh_cpp`) on Ubuntu 24.04. The project README says it was tested in simulation and on two real robots. It originates from a BSc thesis at BME.

## 2. Packages

All packages are under `src/`.

| Package | Contents |
|---|---|
| `multi_diffrobot_exploration` | C++ exploration and coordination nodes, header-only logic in `include/`, `config/explore_params.yaml`, `launch/explore.launch.py`, unit tests |
| `diffrobot_interfaces` | Custom messages |
| `diffrobot_description` | Robot model (xacro, URDF, meshes) and RViz configs |
| `diffrobot_decentralized` | Simulation launch files, worlds (world3 to world6), Nav2 and Gazebo bridge configuration |
| `exploration_eval` | Python evaluation tools: world generator, ground truth, metrics logger, batch runner, analysis, experiment files |
| `slam_toolbox` | Fork of the external slam_toolbox. DACE uses its decentralized multi-robot node, which shares scans between robots. Its internals are not covered here |

The logic worth reading first is in four headers:

- `auction_rounds.hpp`: round timing and team membership.
- `claim_coordination.hpp`: claims, geodesic regions, priority.
- `burgard_assignment.hpp`: the comparison baseline (Burgard et al. 2005).
- `message_loss.hpp`: simulated message loss and disconnection for experiments.

## 3. Nodes, topics and data flow

Each robot runs its own copy of the stack in its own namespace (`robot1`, `robot2`, ...). The namespace, without the slash, is the robot ID. Topic names **without** a leading `/` below are per robot. Names **with** a leading `/` are shared by the team.

### Exploration nodes

These four are started by `explore.launch.py`.

| Node | Subscribes | Publishes | Job |
|---|---|---|---|
| `frontier_detection` | `global_costmap/costmap` and `..._updates`, claim topic, TF | `centroids` (`FrontierData`), markers | Find frontier cells, cluster them, filter and track them |
| `frontier_selection` | `centroids`, costmap and updates, claim topic, TF | `auction_data` (`AuctionData`); `frontier_costs` in Burgard modes | Score and sort frontiers |
| `frontier_auction` | `auction_data`, `frontier_blacklist`, costmap and updates, `/frontier_bids`, `/peer_heartbeat`, `/active_frontier` | `best_frontier` (`PoseStamped`), `/frontier_bids`, `/peer_heartbeat`, `local_blacklist` marker | Run the auction |
| `frontier_goal_sender` | `best_frontier`, TF | claim topic (`ActiveFrontier`), `frontier_blacklist` (`PolygonStamped`), markers | Drive there with Nav2 and report the claim |

The **claim topic** is `/active_frontier` when `multi_robot_aware` is true, otherwise the robot's own `active_frontier`.

`frontier_selection` calls Nav2's `compute_path_to_pose` action (planner `FrontierScorer`). `frontier_goal_sender` uses `navigate_to_pose`. `frontier_detection` can call `global_costmap/get_costmap` if no full costmap arrives at startup.

In Burgard modes the auction also uses `/burgard_bids` (`BurgardBid`) instead of `/frontier_bids`.

### Data flow

```
LiDAR scan -> slam_toolbox <-> /localized_scan, /peer_pose <-> other robots
                 | map
                 v
          Nav2 global costmap
                 v
        frontier_detection --centroids--> frontier_selection
                                                | auction_data
                                                v
 other robots <--/frontier_bids, /peer_heartbeat--> frontier_auction
                                                | best_frontier
                                                v
                                        frontier_goal_sender --> Nav2 --> cmd_vel
                                                |
                                                +--/active_frontier--> all robots
```

### Messages

| Message | Fields that matter |
|---|---|
| `FrontierData` | `centroids`, `cluster_sizes`, `info_gains` |
| `AuctionData` | `sorted_frontiers`, `sorted_frontier_scores`, `robot_position` |
| `FrontierBid` | `robot_id`, `round_id`, `frontier_centroid`, `score`, `robot_position` |
| `PeerHeartbeat` | `robot_id`, `ready`, `participating`, `from_round`, `abstain_round` |
| `ActiveFrontier` | `header`, `robot_id`, `frontier_centroid`. An **empty `frame_id` releases the claim** |
| `FrontierCosts`, `BurgardBid` | Burgard baseline only |

`AuctionClock` and `ExplorationMetrics` are built, but none of the exploration or evaluation code uses them.

### Other nodes in the simulation

For each robot the simulation starts the Gazebo bridge, `robot_state_publisher`, the decentralized slam_toolbox node, Nav2, a static transform `global_odom -> odom` built from the start pose, and `max_range_scan_filter`. The filter turns "no return" LiDAR beams on `scan` into 3 m readings on `scan_filtered`, which the global costmap uses only to clear space.

`exploration_boundary_publisher` is built but not launched. It publishes `/exploration_boundary`, used only when `use_bounding_rectangle` is true.

### Frames

Robots exchange raw map coordinates, so their `map` frames must coincide. This works because every robot's odometry is anchored in a common `global_odom` frame by its **true start pose**.

## 4. Coordination, step by step

### 4.1 Preparing candidates

1. **Detection** (1.5 Hz) marks free-enough cells that border unknown space and are clear of lethal costs. It clusters them and computes centroids. It drops clusters that are too small, too close to obstacles, or with too little information gain (unknown cells hit by rays cast from the centroid). A frontier must be seen twice to be confirmed. Detection normally scans a local window and switches to the whole map when no frontier there is free of other robots' claims.
2. **Selection** computes path length: a Nav2 path for frontiers within `compute_path_range`, otherwise straight-line distance times `correction_factor`.
3. It scores each frontier as `gain^info_gain_weight * exp(-distance_weight * cost) * 1e6`, where gain is the unknown area in m². A claim the robot yields to adds up to `claim_penalty_m` metres to the cost. The robot's current target gets a `hysteresis_factor` bonus.

### 4.2 Claims

A claim is the area around a robot's target, measured **geodesically** (through known free space, and through unknown space at extra cost), stopping at doorways. The penalty is full within 2 m and fades to zero at 5 m.

When two claims conflict, only one robot yields: the **older** claim keeps the area, and claims within 0.5 s of each other go to the higher robot ID. A robot keeps its seniority when it moves to another frontier inside its previous region. Without a conflict, each robot simply avoids the other's area. A released claim lingers for 3 s. An unrefreshed claim expires after 3 s.

### 4.3 One auction round

There is no clock node. Every robot computes `round = floor(time / round_period)` from the shared clock (sim time, or synchronised wall time on real robots).

```
0 s            0.8 s        1.0 s                     2.0 s
|--bid window--|---guard----|--------rest of round--------|
                            deadline
```

1. **Bid.** Each participating robot bids on its best frontier that is not blacklisted or deferred. It republishes the bid every 200 ms. With nothing to bid on, it **abstains** through a heartbeat.
2. **Close.** The round closes as soon as every expected robot has bid or abstained, or at the deadline.
3. **Missing bids.** If a bid is missing, the robot does not evaluate the first time. After `missed_rounds_threshold` (2) such rounds it evaluates with the bids it has.
4. **Group.** Bids whose centroids are within 0.75 m on both axes count as the same frontier.
5. **Pick winners.** In each group the highest score wins; ties go to the higher robot ID.
6. **Proximity suppression.** A winner stands down if a robot bidding elsewhere is within 1.5 m of that frontier, clearly closer to it, and in line of sight. After 3 consecutive suppressions this is bypassed.
7. **Same-round deferral.** If two groups' winners are within 3.5 m (geodesic), the lower-priority one sits out and skips that frontier for 3 s. Priority: continuing its current target, then score, then robot ID. A safety valve stops repeated deferral to a robot that never claims anything.
8. **Act.** A winner publishes `best_frontier`. Losers blacklist the winners' frontiers locally. That entry stays while the winner's claim refreshes it, for at most 30 s.
9. **Claim.** The goal sender sends the Nav2 goal. Once Nav2 accepts it, the sender broadcasts the claim and repeats it every second.

Robots do not wait to reach a goal before the next round: they keep bidding, and a different winning frontier preempts the current goal.

Robots do not necessarily see identical inputs. Each has its own map, and messages can be lost, so agreement is best-effort rather than guaranteed consensus.

### 4.4 Failed goals

If Nav2 aborts a goal with an error code, the goal sender blacklists the spot for `blacklist_timeout_sec`. TF errors are tolerated until 3 happen in a row. An abort with error code 0 is treated as preemption.

### 4.5 Joining, leaving and failing

- **Join.** A robot becomes `ready` when it first receives `auction_data`. It announces a `from_round` at least one full round ahead, so peers know to expect its bids from then. By default it does not wait for teammates (`expected_robots: 0`).
- **Leave cleanly (finish).** After 2 rounds with an empty frontier list, the robot publishes an empty `best_frontier`, sends `participating = false`, releases its claim and, with `return_to_init`, drives home. This is permanent until the node is restarted.
- **Crash or disconnect.** After 3 s without a heartbeat, peers stop expecting the robot's bids. Its claim also expires, so others can take over its area.
- **Rejoin.** Heartbeats that resume simply add the robot again. A restarted node goes through the join procedure.
- **Stall.** A robot that misses its bid window abstains for that round.

Only the coordination layer is covered. A robot whose heartbeat continues while it cannot move is not detected by peers.

### 4.6 Other coordination modes

`coordination_method` is `claims` (DACE, default), `burgard` or `burgard_ig` (Burgard's assignment with DACE's frontier score). Both Burgard modes need `multi_robot_aware: true`. Setting `multi_robot_aware: false` gives the uncoordinated baseline.

## 5. Key parameters

Values are from `config/explore_params.yaml`. **The fallback defaults in the C++ code often differ** (for example `distance_weight` 2.5, `multi_robot_aware` false), so always load the YAML. Use another file with `params_file:=`.

Some tolerances are in **map cells** (0.05 m each).

| Parameter | Default | Meaning |
|---|---|---|
| `multi_robot_aware` | true | Coordinate with other robots |
| `coordination_method` | `claims` | See 4.6 |
| `use_sim_time` | true | Must be false on real hardware |
| `round_period` / `bid_window` / `round_guard` | 2.0 / 0.8 / 0.2 s | Round timing. The guard must exceed clock skew plus latency |
| `heartbeat_period` / `heartbeat_timeout` | 0.5 / 3.0 s | Membership |
| `expected_robots` / `startup_grace_sec` | 0 / 10 s | Wait for the team at startup |
| `missed_rounds_threshold` | 2 | See 4.3 |
| `empty_rounds_to_finish` | 2 | End of exploration |
| `claim_inner_radius` / `claim_outer_radius` | 2.0 / 5.0 m | Claim penalty extent |
| `claim_penalty_m` | 4.0 m | Penalty strength |
| `claim_timeout` / `claim_linger_sec` | 3.0 / 3.0 s | Claim lifetime |
| `claim_conflict_radius` | 3.5 m | Same-round deferral distance |
| `claim_doorway_max_width` | 0.7 m | Gap, after inflation, treated as a doorway |
| `info_gain_weight` / `distance_weight` | 1.0 / 1.0 | Score trade-off |
| `hysteresis_factor` | 1.5 | Bonus for the current target |
| `compute_path_range` / `correction_factor` | 5.0 m / 1.5 | Path cost |
| `frontier_cell_detection_threshold` | 80 | Highest cost for a frontier cell |
| `lethal_cost_threshold` | 85 | Keep equal to `claim_passable_cost` |
| `min_frontier_size` | 10 cells | Noise filter |
| `min_info_gain_cells` | 40 | Noise filter |
| `local_processing_range` | 7.5 m | Side of the local scan window |
| `processing_frequency` | 1.5 Hz | Detection rate |
| `same_centroid_checking_tolerance` | 15 cells | "Same frontier" test |
| `local_blacklist_checking_tolerance` | 20 cells | Auction blacklist and claim matching |
| `global_blacklist_checking_tolerance` | 5 cells | Failed-goal blacklist |
| `robot_proximity_tolerance` | 30 cells | Proximity suppression distance |
| `blacklist_timeout_sec` | 30 s | Failed-goal blacklist duration |
| `return_to_init` | true | Drive home at the end |
| `msg_drop_prob`, `disconnect_robot` | 0.0, "" | Fault injection, off by default |

Robot and Nav2 settings live in `diffrobot_decentralized/config/nav2_params.yaml`: robot radius 0.15 m, global inflation 0.3 m, maximum linear speed 0.15 m/s. SLAM settings are in `slam_toolbox/config/mapper_params_online_multi_async.yaml`.

## 6. Build, simulate, evaluate

### Build

A dev container in `.devcontainer` includes the dependencies. From the workspace root:

```bash
./setup.sh      # rosdep install; uses $ROS_DISTRO and sudo
./build.sh      # colcon build, --merge-install --symlink-install, Debug
source install/setup.bash
export RMW_IMPLEMENTATION=rmw_zenoh_cpp
./test.sh       # colcon test
```

### Simulate

Use one terminal per command, each with the workspace sourced and `RMW_IMPLEMENTATION` set:

```bash
ros2 run rmw_zenoh_cpp rmw_zenohd
ros2 launch diffrobot_decentralized multi_diffrobot_simulation.launch.py
# wait until Nav2 is active for every robot
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot1
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot2
```

The default is two robots in `world3_multi_room_complex`. Useful arguments:

- `headless:=True use_rviz:=False`: no GUI.
- `world:=<full path to .sdf>`.
- `robots:="{name: 'robot1', pose: {x: -2.25, y: 0.0, yaw: 0.0}}; {name: 'robot2', pose: {x: -2.25, y: 1.0, yaw: 0.0}}"`: team and true start poses.

### Evaluate

```bash
ros2 run exploration_eval run_batch world3_ours_2robots --dry-run
ros2 run exploration_eval run_batch world3_ours_2robots        # 10 runs
ros2 run exploration_eval analyze ~/exploration_runs/world3_ours_2robots
```

`run_batch` starts the router, simulation, logger and exploration itself, so do not start them first. An experiment YAML lists worlds, robot counts, seeds and methods; every combination is one run. Methods can override parameters or inject a robot failure. Rerunning a batch skips completed runs, and `--rerun-failed` repeats failed ones.

`analyze` writes `report.md`, CSV files, a LaTeX table and figures into the batch's `analysis/` folder. To log a manual run, use `ros2 launch exploration_eval metrics_logger.launch.py world:=world3_multi_room_complex`.

See `src/exploration_eval/README.md` for metrics, ground-truth generation (`sdf_to_gt`, `gen_world`) and map alignment checks.

## 7. Known limitations and pitfalls

**Running**

- **`run_batch` kills processes.** It stops every running `rmw_zenohd` and kills leftover processes matching Gazebo, Nav2, slam_toolbox, bridge and exploration patterns. Do not run it beside other ROS work on the same machine.
- It refuses to start when less than 6 GB of memory is available. After repeated failures it writes `CHAIN_STOPPED` in the output root; check the machine and delete that file.
- The evaluation README mentions a `world3_smoke` experiment that does not exist. Use `--dry-run` on an existing one.
- `diffrobot_simulation.launch.py` alone does **not** start exploration (the include is defined but never added). Run `explore.launch.py` separately, and give a namespace: the decentralized SLAM node refuses to run without one.
- `diffrobot_decentralized/package.xml` does not list Nav2, slam_toolbox or the Gazebo bridge, so rosdep may not pull in everything the launch files need. The dev container installs Nav2 and the bridge.
- `build.sh` builds in Debug. Keep the build type in mind when measuring performance.

**Behaviour**

- Wrong start poses misalign the robots' frames, which corrupts bids, claims and shared mapping.
- On real robots, clocks must be synchronised (the code suggests chrony). Watch for the "Clock offset" warning.
- If frontiers exist but are all blacklisted, the robot abstains rather than finishing. A repeatedly unreachable frontier can return after each timeout, because the permanent blacklist (`max_blacklist_strikes`) is off by default.
- A robot can also finish early if it gets an empty frontier list for two rounds, including near startup.
- Claims are repeated on a wall-clock timer but expire on the node clock. In a simulation running much faster than real time, they could expire between refreshes.
- The goal sender's duplicate blacklist check has a hard-coded 5-cell tolerance, independent of the YAML.
- Robot IDs are compared as strings for ties, so `robot10` ranks below `robot2`.

**Code and tests**

- Parameters shared by several nodes are declared separately in each. Change them in the `/**` block of the YAML so the nodes stay consistent.
- The C++ tests cover only the Burgard assignment, message loss and blacklist strikes. There are none for `auction_rounds.hpp`, claims or the nodes.
- There is no real-robot launch file in this repository; only an RViz config (`real_single_diffrobot.rviz`) refers to one.
- Several `package.xml` files still have TODO descriptions and licences. The project is Apache 2.0; the slam_toolbox fork stays LGPL.
