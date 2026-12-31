# DACE onboarding guide

This guide is for engineers new to the codebase. Everything here comes from the
repository; paths are relative to the repository root. Read it alongside
`README.md` and `src/exploration_eval/README.md`.

## 1. What the system does

DACE (Decentralized Auction-based Coordinated Exploration) lets a team of
differential-drive robots explore an unknown building together, with no central
coordinator. Each robot:

1. maps with its own slam_toolbox instance and shares laser scans with its peers;
2. finds frontiers (edges between known free and unknown space) on its Nav2 global costmap;
3. scores them by information gain and path cost;
4. bids in short auction rounds and drives to the frontier it wins.

Rounds come from the shared clock (`floor(t / round_period)`), so there is no
auctioneer: every robot evaluates the same bids with the same rules. Robots
broadcast the frontier they are heading to (a "claim"), and the others avoid a
geodesic area around it. The area stops at walls and doorways. Target platform:
Ubuntu 24.04, ROS 2 Kilted, Nav2, Gazebo Ionic, `rmw_zenoh_cpp`.

## 2. Packages (`src/`)

| Package | Contents |
|---|---|
| `multi_diffrobot_exploration` | The exploration and coordination nodes (C++), ROS-free headers in `include/`, `config/explore_params.yaml`, `launch/explore.launch.py`, unit tests |
| `diffrobot_interfaces` | Custom messages shared between nodes and robots |
| `diffrobot_description` | Robot xacro/URDF (Gazebo diff drive, 12 m `gpu_lidar`), meshes, RViz configs |
| `diffrobot_decentralized` | Python package with no nodes: simulation launch files, Gazebo worlds (`worlds/*.sdf`), `config/nav2_params.yaml`, bridge config |
| `exploration_eval` | Evaluation: ground truth from SDF, world generator, metrics logger, batch runner, analysis, experiment files |
| `slam_toolbox` | Modified copy of [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) (LGPL). DACE uses its `decentralized_multirobot_slam_toolbox_node`: robots exchange `LocalizedLaserScan` messages and each builds a global map. See its `docs/decentralized_multi_robot_slam.md`. Treat it as an external dependency |

Key headers in `multi_diffrobot_exploration/include/`:

- `auction_rounds.hpp`: round timing and membership.
- `claim_coordination.hpp`: geodesic claim regions, priority, penalty.
- `burgard_assignment.hpp`: the Burgard et al. 2005 baseline.
- `message_loss*.hpp`: simulated message loss.
- `blacklist_strikes.hpp`: optional permanent blacklisting.

## 3. Nodes, topics and data flow

### Simulation stack

`diffrobot_decentralized/launch/multi_diffrobot_simulation.launch.py` starts one
Gazebo and a `/clock` bridge. For each robot it then starts, in the robot's
namespace:

- the spawn and bridge;
- `robot_state_publisher`;
- slam_toolbox (`online_async_decentralized_multirobot_launch.py`);
- Nav2;
- a static TF `global_odom -> odom` from the start pose;
- `max_range_scan_filter`, which publishes `scan_filtered` with no-return beams clamped to 3 m;
- optionally RViz.

### Exploration nodes

`explore.launch.py` starts four nodes in the given namespace. Each node uses the
namespace, without the leading `/`, as its robot ID.

| Node | Role |
|---|---|
| `frontier_detection` | Mirrors the global costmap (full topic, `_updates`, and a `get_costmap` fallback). It clusters frontier cells into centroids and filters them by clearance and ray-cast information gain. A tracker keeps only stable frontiers. It scans a local window (`local_processing_range`) and switches to a full-map scan when no unclaimed frontier is left nearby |
| `frontier_selection` | Gets the path cost from Nav2's `compute_path_to_pose` (planner `FrontierScorer`). Beyond `compute_path_range`, or when planning fails, it uses `correction_factor` × the straight-line distance. Score = `gain_m2^info_gain_weight · exp(-distance_weight · (cost + claim penalty)) · 1e6`. The robot's own current target is multiplied by `hysteresis_factor` |
| `frontier_auction` | Runs the rounds, bids, evaluates bids and publishes the chosen goal |
| `frontier_goal_sender` | Sends `navigate_to_pose` goals, broadcasts the claim, blacklists failed goals and returns home at the end |

Two other executables are not started by `explore.launch.py`:

- `max_range_scan_filter`: started by the simulation launch.
- `exploration_boundary_publisher`: optional. It publishes the rectangle that `use_bounding_rectangle: true` needs.

### Topics

Per robot (namespaced):

| Topic | Type | From → to |
|---|---|---|
| `global_costmap/costmap` (+`_updates`) | `OccupancyGrid` / `OccupancyGridUpdate` | Nav2 → detection, selection, auction |
| `centroids` | `FrontierData` | detection → selection |
| `auction_data` | `AuctionData` (sorted frontiers, scores, robot position) | selection → auction |
| `frontier_costs` | `FrontierCosts` | selection → auction (Burgard only) |
| `best_frontier` | `PoseStamped` (empty `frame_id` = exploration over) | auction → goal sender |
| `frontier_blacklist` | `PolygonStamped` (goals Nav2 failed) | goal sender → auction |

Shared by all robots:

| Topic | Type | Use |
|---|---|---|
| `/frontier_bids` | `FrontierBid` (robot_id, round_id, centroid, score, robot position) | bids |
| `/peer_heartbeat` | `PeerHeartbeat` (ready, participating, from_round, abstain_round) | membership |
| `/active_frontier` | `ActiveFrontier` (empty `frame_id` = released) | claims, read by detection, selection and auction |
| `/burgard_bids` | `BurgardBid` | Burgard baseline only |

The nodes also publish RViz markers and use the TF frames `map` and
`base_footprint`. The messages `AuctionClock` and `ExplorationMetrics` are not used
by the exploration nodes, and the `auction_clock` node is commented out in
`CMakeLists.txt`.

```
costmap ─► detection ─centroids─► selection ─auction_data─► auction ◄─► /frontier_bids, /peer_heartbeat
              ▲                    (ComputePathToPose)          │  ▲
              └──────── /active_frontier ◄── goal_sender ◄──────┘  └── frontier_blacklist
                        (all robots' claims)  (NavigateToPose)   best_frontier
```

## 4. How the auction works

The scheduling logic is in `auction_rounds.hpp` and the ROS side in
`frontier_auction.cpp`. A tick runs every 0.05 s on the node clock (sim time):

```
|<-- bid_window 0.8 s -->|<- guard 0.2 s ->|<------ rest of the 2.0 s round ------>|
```

### One round

1. **New round.** The node drops old bids. If the robot has had no frontiers for
   `empty_rounds_to_finish` rounds, it finishes exploration (see below).
2. **Bid.** If the robot's `from_round` has come and the bid window is open, it
   snapshots the latest `auction_data` and bids on its best frontier. It skips
   frontiers that are:
   - globally blacklisted: its own Nav2 failures;
   - locally blacklisted: claimed by others, or won by others;
   - deferred (see step 5).

   The bid is published on `/frontier_bids` and republished every 200 ms for the
   rest of the round. With nothing to bid on, the robot *abstains*: it publishes a
   heartbeat with `abstain_round` set. A robot that misses the bid window abstains
   automatically.
3. **Evaluate.** The robot evaluates once every expected bidder has bid or
   abstained (the round "closes early"), or at `bid_window + round_guard`. If bids
   are missing, it skips evaluation until this has happened in
   `missed_rounds_threshold` rounds, then uses the bids it has.
4. **Group and pick winners.** Bids within `same_centroid_checking_tolerance`
   cells of each other in x and y form a group. The highest score wins; on a tie,
   the higher `robot_id` (string comparison) wins.
5. **Act.** What the robot does depends on its group and the result.
   - **Another group:** it locally blacklists that group's winning frontier.
   - **Own group, robot lost:** it locally blacklists the winner's frontier.
   - **Own group, robot won:** two checks come first.
     - *Proximity suppression:* the robot yields if another bidder is within
       `robot_proximity_tolerance` cells of the frontier, clearly closer to it
       (`proximity_closer_ratio`, `proximity_min_gap`) and in line of sight. This
       is bypassed after `max_consecutive_suppressions` rounds.
     - *Claim deferral:* if another group's winner has priority and the robot's
       frontier is within `claim_conflict_radius` (geodesic) of it, the robot sits
       out and skips that frontier for `deferral_hold_sec`. Priority order: a robot
       continuing its current claim, then the higher score, then the higher
       `robot_id`.

     If both checks pass, it publishes the frontier on `best_frontier`.
6. **Navigate and claim.** The goal sender ignores goals within 0.1 m of the
   current one. Any other goal preempts the current Nav2 goal. Once Nav2 accepts a
   goal, the claim is broadcast on `/active_frontier` every
   `active_frontier_broadcast_period`. Reaching, aborting or cancelling the goal
   releases the claim, which then lingers for `claim_linger_sec`. Robots keep
   bidding while driving, so their goals can change mid-way.

**Claims.** `claim_coordination.hpp` grows a bounded Dijkstra region from each
claim through free space. It can also cross unknown space at
`claim_unknown_cost` and can stop at doorways. When two claims share an area, only
the robot without priority yields. The older claim has priority; within
`claim_priority_epsilon` the higher `robot_id` wins. A robot keeps its seniority
while it moves inside its previous claim's region. `frontier_selection` adds
`claim_penalty_m × weight` metres to the cost of a frontier in a region the robot
yields to. The weight is 1 within `claim_inner_radius` and 0 at
`claim_outer_radius`.

### Joining, leaving and failing

- **Joining.** The first `auction_data` message marks a robot ready. It
  optionally waits for `expected_robots` ready robots, but at most
  `startup_grace_sec`. It then sets
  `from_round = current + 1 + join_delay_rounds` and announces it in its
  heartbeats (every `heartbeat_period`). Peers expect its bids from that round on,
  so robots can join at any time.
- **Leaving.** After `empty_rounds_to_finish` rounds without frontiers, the
  auction publishes an empty `best_frontier` and its heartbeat reports
  `participating = false`. Peers stop waiting for it immediately. The goal sender
  releases the claim and, with `return_to_init`, drives the robot back to its start
  pose, retrying up to `max_return_attempts` times.
- **Crash or disconnection.** Peers drop a robot after `heartbeat_timeout` of
  silence. Until then its bids count as missing (step 3). Its claims expire after
  `claim_timeout`, and its local-blacklist entries expire after 3 × the broadcast
  period without a refresh. A robot that comes back is tracked again from its next
  heartbeat.
- **Clock skew.** A heartbeat stamped more than `round_guard` away from local time
  logs a warning.

### Other modes

- `multi_robot_aware: false`: the robot runs uncoordinated. It takes the first
  non-blacklisted frontier and never bids.
- `coordination_method: burgard` or `burgard_ig`: the same rounds and
  heartbeats, but the greedy assignment of Burgard et al. replaces bidding.
  `burgard_ig` uses DACE's utility in that assignment.

## 5. Important parameters

The values below are from `multi_diffrobot_exploration/config/explore_params.yaml`,
which is loaded by default. Override the file with `params_file:=`.

| Parameter | Node | Value |
|---|---|---|
| `multi_robot_aware`, `coordination_method` | all | `true`, `"claims"` |
| `same_centroid_checking_tolerance` | auction, selection | 15 cells |
| `claim_timeout`, `claim_linger_sec` | claims | 3.0 s, 3.0 s |
| `claim_inner_radius`, `claim_outer_radius` | claims | 2.0 m, 5.0 m |
| `claim_unknown_cost` | claims | 2.0 |
| `msg_drop_prob`, `disconnect_robot` | experiments | 0.0, `""` (off) |
| `processing_frequency`, `local_processing_range` | detection | 1.5 Hz, 7.5 m |
| `min_info_gain_cells` | detection | 40 |
| `compute_path_range`, `correction_factor` | selection | 5.0 m, 1.5 |
| `info_gain_weight`, `distance_weight` | selection | 1.0, 1.0 |
| `hysteresis_factor`, `claim_penalty_m` | selection | 1.5, 4.0 m |
| `round_period`, `bid_window`, `round_guard` | auction | 2.0, 0.8, 0.2 s |
| `heartbeat_period`, `heartbeat_timeout` | auction | 0.5 s, 3.0 s |
| `join_delay_rounds`, `expected_robots`, `startup_grace_sec` | auction | 1, 0, 10 s |
| `empty_rounds_to_finish`, `missed_rounds_threshold` | auction | 2, 2 |
| `enable_claim_deferral`, `claim_conflict_radius` | auction | `true`, 3.5 m |
| `blacklist_timeout_sec`, `return_to_init` | goal sender | 30 s, `true` |

## 6. Build, simulate, evaluate

```bash
./setup.sh && ./build.sh        # rosdep install; colcon build --merge-install --symlink-install (Debug)
source install/setup.bash
export RMW_IMPLEMENTATION=rmw_zenoh_cpp
./test.sh                       # colcon test
```

`.devcontainer/` contains a ready image with ROS Kilted, Gazebo, Nav2 and rmw_zenoh.

**Simulation.** Run each command in its own terminal:

```bash
ros2 run rmw_zenoh_cpp rmw_zenohd
ros2 launch diffrobot_decentralized multi_diffrobot_simulation.launch.py
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot1
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot2
```

The default is world3 with robot1 and robot2. Useful arguments:

- `world:=<sdf>`: another world.
- `robots:="{name: 'robot3', pose: {x: ..., y: ..., yaw: ...}}; ..."`: the team.
  Use the same names as `namespace:=`. The poses must be the real start poses,
  because they define the shared `global_odom` frame.
- `headless:=True use_rviz:=False`: no GUI.

**Evaluation.**

```bash
ros2 run exploration_eval run_batch world3_cmp_r3 --dry-run
ros2 run exploration_eval run_batch world3_cmp_r3
ros2 run exploration_eval analyze ~/exploration_runs/world3_cmp_r3
```

An experiment file (`exploration_eval/experiments/*.yaml`) lists worlds, robot
counts, seeds and methods. A method can set parameter `overrides`, another
`workspace`, or a `failure`. For each combination, `run_batch` takes these steps:

1. starts a Zenoh router and the headless simulation, and waits for Nav2;
2. starts the metrics logger;
3. starts every robot's exploration at once;
4. stops everything when the robots are finished and home, or on timeout.

Each run uses its own `ROS_DOMAIN_ID` and `GZ_PARTITION`. `analyze` writes a
report, CSVs, a LaTeX table and figures. After running `sdf_to_gt` or
`gen_world`, rebuild `exploration_eval` so the files are installed.

## 7. Known limitations and pitfalls

- **Code defaults differ from the YAML.** Without `explore_params.yaml`, nodes
  behave differently. In the code, `multi_robot_aware` is `false`,
  `claim_unknown_cost` is 0.0, `distance_weight` is 2.5, `compute_path_range` is
  15 m and `return_to_init` is `false`.
- **A namespace is required.** The robot ID is the namespace, and heartbeats with
  an empty ID are ignored.
- **Clocks must agree** within `round_guard`. On real robots the code assumes
  chrony-synced time.
- **Timers mix clocks.** Claim broadcasts, detection and blacklist cleanup run on
  wall timers, while rounds and claim ages use sim time. Be careful when the
  simulation runs much faster or slower than real time.
- **Robots can disagree.** Each robot evaluates only the bids it received, so
  under message loss two robots can choose the same frontier. Claims and deferral
  reduce this but do not prevent it.
- **No real-robot launch files.** The README mentions tests on real robots, but
  the repository has only an RViz config for that.
- **Exploration is a separate launch.** `diffrobot_simulation.launch.py` creates
  an exploration include but never adds it to the launch description.
- **`run_batch` stops every `rmw_zenohd`** by default, including one you started
  by hand. After repeated failures it writes `~/exploration_runs/CHAIN_STOPPED`,
  which blocks further batches until you delete it.
- **`world3_smoke` does not exist.** `exploration_eval/README.md` uses it as an
  example, but there is no such experiment file.
- **Burgard traffic is not counted.** The metrics logger's default coordination
  traffic rule does not include `/burgard_bids`.
- **Some core headers have no unit tests.** Tests cover only
  `burgard_assignment`, `message_loss` and `blacklist_strikes`. There are none for
  `auction_rounds` or `claim_coordination`.
- **Do not edit generated worlds (world4–6) by hand.** Change
  `world_templates.py` and regenerate them.
