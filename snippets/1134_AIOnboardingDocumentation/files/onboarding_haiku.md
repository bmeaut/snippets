# DACE onboarding

This page is for engineers new to the DACE code base. The source is the reference:
when this page and the code disagree, trust the code and fix this page.

## 1. What the system does

DACE (Decentralized Auction-based Coordinated Exploration) lets a team of ground robots
map an unknown building together. Each robot builds its own map, finds frontiers
(boundaries between known free space and unknown space), and drives to the frontier it
values most. There is no central coordinator. The robots bid in short auction rounds on
a shared clock, and every robot applies the same rules to the same bids, so they agree
on assignments without an auctioneer.

The stack uses ROS 2 (Kilted), Nav2, Gazebo and Zenoh. The README says it was tested in
simulation and on two real robots, but the repo has no real-robot bring-up launch, only
an RViz config (`real_single_diffrobot.rviz`).

## 2. Packages

| Package | Contents |
|---|---|
| `multi_diffrobot_exploration` | C++ nodes: `frontier_detection`, `frontier_selection`, `frontier_auction`, `frontier_goal_sender`, plus `max_range_scan_filter` and `exploration_boundary_publisher`. Headers in `include/` (round clock, claims, Burgard baseline). Parameters in `config/explore_params.yaml`. |
| `diffrobot_interfaces` | Custom messages (section 3). |
| `diffrobot_description` | Diff-drive robot model and Gazebo plugins. Simulated LiDAR: 1600 samples, 10 Hz, 12 m range. |
| `diffrobot_decentralized` | Simulation and Nav2 bring-up launches, `config/nav2_params.yaml`, and the worlds. |
| `exploration_eval` | Evaluation: ground truth from SDF, generated worlds, metrics logger, `run_batch`, `analyze`, and 37 experiment files. It reads topics and world files only. |
| `slam_toolbox` | A modified copy of upstream slam_toolbox (LGPL) with decentralized multi-robot mapping. Needed, but not documented here; start from `docs/decentralized_multi_robot_slam.md`. |

## 3. Nodes, topics and data flow

Each robot runs inside its own namespace (`robot1`, `robot2`, ...), which is its identity.
`explore.launch.py namespace:=<robot>` starts the four exploration nodes; the simulation
launch starts SLAM and Nav2 per robot.

### Per-robot pipeline

```
Nav2 global costmap (global_costmap/costmap, _updates)
   │
   ▼
frontier_detection ── centroids (FrontierData) ──▶ frontier_selection
                                                      │  scores frontiers: info gain,
                                                      │  path cost, claim penalty
                                                      ▼
                                              auction_data (AuctionData)
                                                      │
                                                      ▼
   /peer_heartbeat ◀──▶ frontier_auction ◀──▶ /frontier_bids (every robot)
                             │
                             ▼ best_frontier (PoseStamped)
                      frontier_goal_sender ──▶ Nav2 navigate_to_pose
                             │
                             └──▶ /active_frontier (claim, every 1 s)
```

- `frontier_detection` clusters frontier cells from the global costmap into centroids
  (1.5 Hz in the shipped config). It switches between a local window and a global scan
  when no unclaimed frontier is nearby.
- `frontier_selection` gets path costs from Nav2's `FrontierScorer` planner
  (`compute_path_to_pose`). Beyond `compute_path_range` it uses a straight-line estimate
  times `correction_factor`. It publishes the ranked centroids as `auction_data`.
- `frontier_auction` runs the rounds, exchanges bids and heartbeats, and publishes
  `best_frontier` when this robot wins.
- `frontier_goal_sender` sends goals to Nav2 (`navigate_to_pose`), publishes the robot's
  claim, keeps its own blacklist of failed goals, and returns home when exploration ends.

### Messages (`diffrobot_interfaces`)

| Message | Topic | Publisher → readers | Content and rate |
|---|---|---|---|
| `PeerHeartbeat` | `/peer_heartbeat` (global) | auction → auction | ready, participating, from_round, abstain_round. Every 0.5 s and on state change. |
| `FrontierBid` | `/frontier_bids` (global) | auction → auction | One bid per round. Re-sent every 200 ms for the rest of the round. |
| `ActiveFrontier` | `/active_frontier` (global when multi_robot_aware) | goal sender → detection, selection, auction | The claim, every 1 s. An empty frame id means released. |
| `FrontierData` | `centroids` | detection → selection | Centroids, cluster sizes, info gains. |
| `AuctionData` | `auction_data` | selection → auction | Sorted frontiers, scores, robot position. |
| `FrontierCosts`, `BurgardBid` | `frontier_costs`, `/burgard_bids` | Burgard baseline only. | |

`AuctionClock.msg` and `ExplorationMetrics.msg` are unused (section 7). Other topics:
the global costmap, the per-robot `frontier_blacklist` and `local_blacklist`, and
`/exploration_boundary`, which matters only with `use_bounding_rectangle`.

A topic with a leading `/` is shared by all robots. A relative topic is namespaced and
stays inside one robot.

### Mapping and simulation

Each robot runs a slam_toolbox instance that publishes its map in the robot's namespace.
The robots exchange localized scans on `/localized_scan` (transient-local QoS) and peer
poses on `/peer_pose`. The simulation launch also runs `max_range_scan_filter` for each
robot. It turns no-return beams into returns at `clear_range_cap`, so the costmap can clear
free space up to that distance. The simulation launch sets this cap to 3.0 m; the node's own
default is 6.0 m. In `nav2_params.yaml` the global costmap reads both `scan` and
`scan_filtered`, and the local costmap reads `scan` only.

## 4. The coordination (auction) step by step

The logic is in `frontier_auction.cpp`, with the round clock in `auction_rounds.hpp`.

### 4.1 Rounds without a clock node

Every robot derives the round from its own clock: `round = floor(t / round_period)`.
With the shipped values (2.0 s period, 0.8 s bid window, 0.2 s guard), a round is laid out
as follows:

1. **0.0 – 0.8 s, bid window.** Each participating robot publishes its best frontier that
   is not blacklisted, as a `FrontierBid`. Robots that have no frontier publish an abstain.
2. **Bids arrive.** A round closes early once every expected bidder has either bid or
   abstained. Otherwise it closes at 1.0 s (`bid_window + round_guard`).
3. **Evaluation.** Each robot evaluates the bids of the round locally, using the same rules.

Clocks must agree to within `round_guard` (0.2 s). The auction warns when a peer's
heartbeat timestamp is further away than that.

### 4.2 One round, in detail

1. Bids for the round are filtered by `round_id` and grouped. Two bids are for the same
   frontier when their centroids are within `same_centroid_checking_tolerance` cells.
2. If some expected bids are missing, the robot logs it and skips the decision. After
   `missed_rounds_threshold` (2) consecutive rounds with missing bids, it decides with the
   bids it has.
3. In each group, the winner is the highest score. A tie goes to the larger `robot_id`
   string comparison.
4. A robot that wins an uncontested group still has to pass two checks. The first is a
   proximity check: if another robot is clearly closer to the frontier, with line of
   sight and within `robot_proximity_tolerance` (30 cells, 1.5 m), the robot leaves the
   frontier open and does not go. The second is claim deferral (section 4.3).
5. A robot that wins a contested group publishes `best_frontier`. The goal sender then
   takes over.
6. A robot that lost a group blacklists that group's winning centroid locally. The entry
   stays while the winning robot keeps claiming that frontier. It expires when the claim
   has not been refreshed for three broadcast periods, or after `auction_blacklist_timeout`
   at the latest. The robot's next bid is then a different frontier.

Scoring, in `frontier_selection.cpp`:

```
score = (info_gain · res²)^info_gain_weight · exp(−distance_weight · (path_cost + claim_penalty)) · 1e6
```

The hysteresis factor (1.5) multiplies the score of the robot's current target. The
claim penalty is `claim_penalty_m` times the weight of the other robots' claim fields at
that frontier, so it adds extra "travel distance" when a frontier lies in another robot's
room.

### 4.3 Claims and deferral

Claims keep robots in separate rooms. A robot's claim is its current goal, broadcast on
`/active_frontier`. `claim_coordination.hpp` turns it into a geodesic region: a bounded
Dijkstra through known free cells that stops at doorways. When two claims overlap, the
one with priority keeps the area and the other robot pays a penalty. Priority goes to a
robot continuing its target, then the higher score, then the larger `robot_id`. A released
claim keeps protecting its area for `claim_linger_sec`.

Deferral works inside one round. If a robot's winning frontier lies within
`claim_conflict_radius` of a higher-priority winner's region, the robot sits out the round
and holds that frontier back for `deferral_hold_sec`. Two safety valves stop deadlocks:
`max_consecutive_deferrals` and `max_consecutive_suppressions`.

### 4.4 Joining, leaving and failure

- **Joining.** A robot becomes `ready` when it has frontier data. At start-up it waits
  until `expected_robots` are ready, or until `startup_grace_sec` (10 s) has passed. Then
  it sets `from_round = current round + 1 + join_delay_rounds` (two rounds with the
  default of 1). Its heartbeat announces this, so peers expect its bids only from that
  round on. A robot that joins in the middle of a run follows the same path.
- **Leaving.** When no frontiers remain for `empty_rounds_to_finish` (2) rounds in a row,
  the robot sends an empty selection, stops bidding and publishes `participating: false`.
  Peers stop waiting for it at once. It then returns home if `return_to_init` is on.
- **Failure.** A robot that stops sending heartbeats is dropped by its peers after
  `heartbeat_timeout` (3.0 s), and its bids are no longer expected. Its claim expires after
  `claim_timeout` (3.0 s). A robot whose node stalls past the bid window abstains. A round
  that ends while the robot is still bidding is skipped.

The code has no separate recovery step for a failed robot's work. The surviving robots keep
bidding on whatever frontiers remain, which is how the failed robot's area gets explored.
That is what the code implies. The failure experiments in `exploration_eval` measure it.

### 4.5 Alternatives

`coordination_method` selects `claims` (DACE, the default), `burgard` (the Burgard et al. 2005
baseline: greedy assignment from all bids, reassigned every `burgard_reassign_period`), or
`burgard_ig` (the same assignment using DACE's utility). `multi_robot_aware: false` turns the
auction off, so each robot takes its best unblacklisted frontier.

## 5. The most important parameters

Shipped values are in `explore_params.yaml`, applied to every node. Use `params_file:=` for another.

| Parameter (node) | Shipped | What it controls |
|---|---|---|
| `multi_robot_aware` (all) | `true` | Turns the auction and claims on. |
| `use_sim_time` (all) | `true` | The rounds run on this clock. Real robots need `false` or a chrony-synced clock. |
| `round_period` (auction) | 2.0 s | Length of one auction round. |
| `bid_window` (auction) | 0.8 s | Time after the round starts in which bids are made. |
| `round_guard` (auction) | 0.2 s | Gap between bid window and deadline. Must exceed clock skew and latency. |
| `heartbeat_period` / `heartbeat_timeout` (auction) | 0.5 s / 3.0 s | Membership and failure detection. |
| `join_delay_rounds` (auction) | 1 | Rounds a new robot announces before it bids. |
| `expected_robots` / `startup_grace_sec` (auction) | 0 / 10.0 s | Wait for this many ready robots before the first bid. |
| `empty_rounds_to_finish` (auction) | 2 | Rounds without frontiers before a robot stops. |
| `missed_rounds_threshold` (auction) | 2 | Rounds with missing bids before deciding anyway. |
| `claim_timeout` (detection, selection, auction) | 3.0 s | A claim without a refresh is dropped. |
| `claim_outer_radius` (detection, selection, auction) | 5.0 m | Geodesic reach of a claim; the penalty fades to 0 here. |
| `claim_conflict_radius` (auction) | 3.5 m | Range of deferral. |
| `claim_penalty_m` (selection) | 4.0 m | Extra travel distance for a frontier in another robot's claimed area. |
| `distance_weight` / `info_gain_weight` (selection) | 1.0 / 1.0 | Trade-off between path cost and information gain. |
| `compute_path_range` (selection) | 5.0 m | Beyond this, a straight-line estimate is used. |
| `blacklist_timeout_sec` (goal sender) | 30.0 s | How long a failed goal stays blacklisted. |
| `return_to_init` (goal sender) | `true` | Return to the start pose after exploration. |

**Code defaults differ from the shipped YAML for several parameters.** For example, in
`frontier_selection.cpp` the code defaults are `distance_weight` 2.5, `compute_path_range` 15.0
and `correction_factor` 1.2; in `frontier_auction.cpp` `auction_blacklist_timeout` is 60.0 and
`same_centroid_checking_tolerance` is 30.0; in `frontier_detection.cpp` `local_processing_range`
is 20.0 and `min_frontier_size` is 6. `multi_robot_aware` also defaults to `false` in the code.
Anything that starts a node without the shipped YAML gets the code defaults. Check the
effective values with `ros2 param dump /<robot>/frontier_auction`, or read the
`explore_params.yaml` that `run_batch` writes into every run folder.

## 6. Build, simulate, evaluate

### 6.1 Build

Use Ubuntu 24.04 with ROS 2 Kilted, Nav2 and Gazebo, or the `.devcontainer` (it sets
`RMW_IMPLEMENTATION=rmw_zenoh_cpp`). Then:

```bash
./setup.sh      # sudo apt-get update; rosdep install for src/
./build.sh      # colcon build --merge-install --symlink-install (Debug)
source install/setup.bash
export RMW_IMPLEMENTATION=rmw_zenoh_cpp
```

`setup.sh` installs only what each package declares, so check the `package.xml` files
first. (See section 7.)

Run the tests with `./test.sh`. This covers the three C++ tests in
`multi_diffrobot_exploration` and the pytest suite of `exploration_eval`.

### 6.2 Simulation

Start each of these in its own terminal:

```bash
ros2 run rmw_zenoh_cpp rmw_zenohd
ros2 launch diffrobot_decentralized multi_diffrobot_simulation.launch.py
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot1
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot2
```

Useful arguments of the simulation launch: `robots:=` (a `;`-separated list of
`{name, pose}` entries; the name is the namespace and must match the `namespace:=` you pass
to `explore.launch.py`), `world:=` (default `world3_multi_room_complex.sdf`), `headless:=True`,
`use_rviz:=False`. The default team is `robot1` at (-2.25, 0.0) and `robot2` at (-2.25, 1.0).
The start poses must be the real ones, because all robots share a frame built from them.

Other worlds: `world4_hospital_ward`, `world5_university_floor`, `world6_warehouse`.

### 6.3 Evaluation

Experiment files live in `exploration_eval/experiments/`. Every combination of `worlds`,
`robots`, `seeds` and `methods` is one run.

```bash
colcon build --merge-install --packages-select diffrobot_decentralized exploration_eval
ros2 run exploration_eval run_batch world3_ours_2robots --dry-run   # list runs and commands
ros2 run exploration_eval run_batch world3_ours_2robots             # 10 runs
ros2 run exploration_eval analyze ~/exploration_runs/<batch folder>
```

`run_batch` starts the headless simulation, waits for Nav2, starts the metrics logger, starts
all exploration nodes together, and stops everything when the robots are home or a limit
is reached. Each run folder under `~/exploration_runs/<batch>/` holds `run_meta.json`, the
effective `explore_params.yaml`, the logs and `summary.json`. Runs with a real-time factor
below 0.8 are marked invalid. Restarting a batch skips finished runs. For a short check, use
`world3_ours_1robot` or `world3_ours_2robots`. (The README's `world3_smoke` does not exist.)

`analyze` writes `report.md`, statistics, LaTeX tables and figures. Pass `--reference` to
name the baseline method.

## 7. Limitations and pitfalls

- **Default values disagree.** Section 5 lists the most important cases. Any change to the
  shipped YAML should be checked against the code default too.
- **Clock sync.** Rounds only line up when clocks agree within `round_guard` (0.2 s). In
  simulation, every node uses `/clock`. On real robots nothing in this repo sets that up.
- **Names are identity.** The namespace is the `robot_id`. Ties compare strings, so `robot10`
  sorts before `robot2`.
- **Launch dependencies are undeclared.** `diffrobot_decentralized/package.xml` declares only
  `rclpy`, `std_msgs` and `diffrobot_interfaces`, but its launch files also need `ros_gz_sim`,
  `ros_gz_bridge`, `slam_toolbox`, `robot_state_publisher`, `rviz2` and Nav2. `rosdep` will
  not install them.
- **Dead code and stale names.** `diffrobot_simulation.launch.py` builds an `exploration`
  include but never adds it, so start `explore.launch.py` by hand. `AuctionClock.msg` and
  `ExplorationMetrics.msg` are unused, and the metrics code still lists `/auction_clock`.
- **Shared processes.** `run_batch` stops every running `rmw_zenohd` and kills leftover ROS
  and Gazebo processes before each run. Do not run it while other ROS work is running. After
  repeated failures it writes `CHAIN_STOPPED`, which blocks later batches until deleted.
- **Message loss only affects coordination.** It drops bids, heartbeats and claims, not scans
  or poses.
- **Simulation-specific choices.** The 3.0 m scan clamp, `use_sim_time: true` and the headless
  flags were set for Gazebo. Check them on hardware.
- **Documentation drift.** `diffrobot_description/README.md` is template text. The top-level
  README mentions `world3_smoke`, which does not exist.
- **Comparisons need baselines.** The failure, loss and disconnect experiments compare against
  earlier runs (for example `world3_cmp_r3`) with the same seeds. Run the baseline first.
- **Licences.** The top-level README says Apache 2.0; `slam_toolbox` keeps its LGPL licence.
