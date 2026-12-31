# DACE onboarding guide

Every technical statement below has a reference in square brackets to its source file, relative to the repository root. "Code default" is the value a node declares in C++. "YAML" is the value in the parameter file that the launch files load.

---

## 1. What the system does

DACE (Decentralized Auction-based Coordinated Exploration) lets a team of ground robots explore an unknown building together without a central coordinator [README.md:1-7]. Each robot builds its own map, scores the frontiers (boundaries between known free space and unknown space) and takes part in short auction rounds. Every robot applies the same rules to the same bids, so all robots reach the same result without an auctioneer [README.md:3-7]. The README says the system was tested in simulation and on two real robots [README.md:9].

Stack: Ubuntu 24.04, ROS 2 Kilted with Nav2, Gazebo Ionic and the Zenoh middleware `rmw_zenoh_cpp` [README.md:30-35]. A development container is in `.devcontainer` [README.md:37] [.devcontainer/Dockerfile:50].

---

## 2. Packages

| Package | What it contains |
|---|---|
| `multi_diffrobot_exploration` (C++) | Six nodes: `frontier_detection`, `frontier_selection`, `frontier_auction`, `frontier_goal_sender`, `exploration_boundary_publisher` and `max_range_scan_filter` [src/multi_diffrobot_exploration/CMakeLists.txt:28-46]. Header-only logic for round scheduling, claims, the Burgard baseline, simulated message loss and goal-failure strikes [src/multi_diffrobot_exploration/include/]. Parameters are in `config/explore_params.yaml`; the launch file is `launch/explore.launch.py`. |
| `diffrobot_interfaces` | Nine messages, including `FrontierData`, `AuctionData`, `FrontierBid`, `ActiveFrontier`, `PeerHeartbeat`, `BurgardBid` and `FrontierCosts` [src/diffrobot_interfaces/CMakeLists.txt:14-25]. |
| `diffrobot_description` | The robot model (xacro/URDF) and meshes [src/diffrobot_description/urdf/]. |
| `diffrobot_decentralized` | Simulation launch files, four Gazebo worlds, the Nav2 parameters and the `ros_gz_bridge` configuration [src/diffrobot_decentralized/launch/] [src/diffrobot_decentralized/worlds/] [src/diffrobot_decentralized/config/]. |
| `exploration_eval` (Python) | The evaluation framework. Its console scripts are `sdf_to_gt`, `check_map_alignment`, `metrics_logger`, `run_batch`, `analyze` and `gen_world` [src/exploration_eval/setup.py:33-42]. It also holds the experiment files and the world ground truth [src/exploration_eval/experiments/] [src/exploration_eval/worlds/]. |
| `slam_toolbox` | A modified copy of slam_toolbox (version 2.9.0, LGPL) with decentralized multi-robot mapping [README.md:28,104-106] [src/slam_toolbox/package.xml:5,11]. **This guide does not document its internals.** Each simulated robot runs `decentralized_multirobot_slam_toolbox_node` [src/slam_toolbox/launch/online_async_decentralized_multirobot_launch.py:51-65]. The robots exchange `LocalizedLaserScan` messages and `/peer_pose` [src/slam_toolbox/src/slam_toolbox_decentralized_multirobot.cpp:100-111]. |

---

## 3. Nodes, topics and data flow

`explore.launch.py` starts the four exploration nodes in the robot's namespace (for example `robot1`) [src/multi_diffrobot_exploration/launch/explore.launch.py:22,37-79]. A robot's ID is its namespace without the leading `/` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:154-155]. Topic names starting with `/` are shared by all robots.

```
Nav2 global costmap ──global_costmap/costmap (+ _updates)──► frontier_detection
frontier_detection ──centroids (FrontierData)──► frontier_selection
frontier_selection ──compute_path_to_pose ("FrontierScorer")──► Nav2
frontier_selection ──auction_data (AuctionData)──► frontier_auction
frontier_auction ◄──► /frontier_bids (FrontierBid), /peer_heartbeat (PeerHeartbeat)
frontier_auction ──best_frontier (PoseStamped)──► frontier_goal_sender
frontier_goal_sender ──navigate_to_pose──► Nav2
frontier_goal_sender ──/active_frontier (ActiveFrontier)──► detection, selection, auction
frontier_goal_sender ──frontier_blacklist (PolygonStamped)──► frontier_auction
```

**`frontier_detection`**
- Reads the global costmap and its `_updates` topic, and `/active_frontier` [src/multi_diffrobot_exploration/src/frontier_detection.cpp:75-83,139-144]. Publishes `centroids` [frontier_detection.cpp:82].
- If no full costmap arrives within `costmap_request_delay` (3.0 s), it requests one from Nav2's `get_costmap` service [frontier_detection.cpp:88-107].
- Each cycle, it finds frontier cells, clusters them and drops clusters below `min_frontier_size` [frontier_detection.cpp:467-678]. It drops centroids near lethal cells or with low information gain, which is the count of unknown cells that rays from the centroid reach [frontier_detection.cpp:736-803,916-957]. Only frontiers confirmed over several cycles are published [frontier_detection.cpp:834-914,959-986].
- It starts in local mode, scanning a window around the robot. It switches to a global scan when no unclaimed frontier is left there, and back when one is within half of `local_processing_range` [frontier_detection.cpp:395-420,1039-1066,1151].

**`frontier_selection`**
- Reads `centroids`, the costmap, and `/active_frontier` when coordinating [src/multi_diffrobot_exploration/src/frontier_selection.cpp:106-126].
- Path cost: for centroids closer than `compute_path_range` it asks Nav2 for a path with planner `FrontierScorer`. Farther centroids and failed requests get `correction_factor` × straight-line distance [frontier_selection.cpp:255-268,287,296-335] [src/diffrobot_decentralized/config/nav2_params.yaml:335,354].
- Score: `utility^info_gain_weight × exp(−distance_weight × cost) × 1e6`, where utility is information gain in m² [frontier_selection.cpp:387,454-457]. Frontiers in a yielded claim's area get `claim_penalty_m` × weight added to the cost. The robot's own target is multiplied by `hysteresis_factor` [frontier_selection.cpp:371-409].
- Publishes the sorted frontiers and scores on `auction_data` [frontier_selection.cpp:411-429]. In Burgard modes it also publishes `frontier_costs` [frontier_selection.cpp:98-102,435-450].

**`frontier_auction`** runs the rounds (Section 4). It uses `/frontier_bids`, `/peer_heartbeat`, `/active_frontier`, `frontier_blacklist` and the costmap, and publishes `best_frontier` [frontier_auction.cpp:131-164]. Burgard modes add `frontier_costs` and `/burgard_bids` [frontier_auction.cpp:190-197].

**`frontier_goal_sender`**
- Sends each `best_frontier` to Nav2 `navigate_to_pose`, skipping duplicates and blacklisted goals [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:69-73,120-171].
- Once Nav2 accepts a goal, it claims the target on `/active_frontier` every `active_frontier_broadcast_period`. An empty frame ID releases the claim [frontier_goal_sender.cpp:78-80,322-370].
- Aborted goals go on `frontier_blacklist` [frontier_goal_sender.cpp:394-459].
- An empty-frame `best_frontier` ends exploration. The node then releases its claim and, if `return_to_init` is set, drives home [frontier_goal_sender.cpp:193-214].

**Helper nodes**
- `max_range_scan_filter` turns `scan` into `scan_filtered` by capping beams with no return [src/multi_diffrobot_exploration/src/max_range_scan_filter.cpp:33-47]. The simulation sets the cap to 3.0 m [src/diffrobot_decentralized/launch/multi_diffrobot_simulation.launch.py:100-112]. The global costmap uses `scan_filtered` only to clear cells [nav2_params.yaml:252,269-273].
- `exploration_boundary_publisher` publishes a rectangle on `/exploration_boundary`, from parameters or two RViz clicks [src/multi_diffrobot_exploration/src/exploration_boundary_publisher.cpp:13-61]. Detection uses it only when `use_bounding_rectangle` is true [frontier_detection.cpp:113-124]. No launch file starts this node.

---

## 4. How the coordination works

### 4.1 Rounds without a clock node

Each robot computes the round from the shared clock as `round = floor(t / round_period)`. Bidding happens in the first `bid_window` seconds, and evaluation is due at `bid_window + round_guard` [src/multi_diffrobot_exploration/include/auction_rounds.hpp:6-17,59-69]. The scheduler tick and the heartbeats run on the node clock, which is sim time in simulation [frontier_auction.cpp:165-172]. The node refuses to start unless `bid_window + round_guard < round_period` [frontier_auction.cpp:122-127].

### 4.2 One round, step by step

1. **New round.** The robot drops old bids. After `empty_rounds_to_finish` rounds without frontiers, it finishes (see 4.4) [frontier_auction.cpp:345-379].
2. **Start or abstain.** If the robot participates, its `from_round` has come and the bid window is open, it bids. If it missed the window, it abstains [auction_rounds.hpp:221-233].
3. **Bid.** The robot takes its best frontier that is not on the global blacklist, the local blacklist or the deferred list [frontier_auction.cpp:258-277]. It publishes a `FrontierBid` with robot ID, centroid, score, round ID and position on `/frontier_bids`, and republishes it every 200 ms [frontier_auction.cpp:152,453-504] [src/diffrobot_interfaces/msg/FrontierBid.msg:1-5]. With nothing to bid on, it abstains and announces this in its heartbeat (`abstain_round`), so peers stop waiting for it [frontier_auction.cpp:400-405] [auction_rounds.hpp:133-148].
4. **Close.** The round closes early when every expected bidder has bid or abstained, otherwise at the deadline [auction_rounds.hpp:235-249].
5. **Missing bids.** Evaluation is skipped until bids have been missing `missed_rounds_threshold` times. After that the robot evaluates with partial bids [frontier_auction.cpp:529-544].
6. **Group.** Bids whose centroids are within `same_centroid_checking_tolerance` cells in x and y form one group [frontier_auction.cpp:568-591,780-788].
7. **Winners.** The highest score wins a group. On a tie, the higher `robot_id` wins [frontier_auction.cpp:790-812]. A robot that bid alone wins automatically [frontier_auction.cpp:632-643]. Losers blacklist the winner's frontier locally. Winners of other groups are blacklisted too [frontier_auction.cpp:603-629,844-855].
8. **Proximity suppression.** A winner stays put if another robot is clearly closer to the frontier: within `robot_proximity_tolerance`, closer by `proximity_closer_ratio` / `proximity_min_gap`, and with line of sight on the costmap. This check is skipped after `max_consecutive_suppressions` rounds in a row [frontier_auction.cpp:654-778].
9. **Claim deferral.** A winner sits out if its frontier lies within `claim_conflict_radius` (geodesic) of another winner with priority. Priority goes first to a robot continuing its target, then to the higher score, then to the higher `robot_id`. The frontier is skipped for `deferral_hold_sec`, with a safety valve after `max_consecutive_deferrals` [frontier_auction.cpp:1010-1104].
10. **Act.** The winner publishes `best_frontier`, and its goal sender claims it [frontier_auction.cpp:279-284] [frontier_goal_sender.cpp:333-337].

### 4.3 Claims

Every node tracks all claims. A claim expires after `claim_timeout` without a refresh, and a released claim lingers for `claim_linger_sec` [src/multi_diffrobot_exploration/include/claim_coordination.hpp:404-452]. Each claim covers a region grown through free cells, and through unknown cells at `claim_unknown_cost`; the region stops at doorways [claim_coordination.hpp:6-28,155-170].

When two claims are in the same area, the older one keeps it. If they were made within `claim_priority_epsilon` of each other, the higher `robot_id` keeps it. The other robot applies the penalty, which is 1 inside `claim_inner_radius` and fades to 0 at `claim_outer_radius` [claim_coordination.hpp:172-180,470-483,561-575]. In the auction node, other robots' claims become local blacklist entries. An entry expires after 3 × `active_frontier_broadcast_period` without a refresh, or after `auction_blacklist_timeout` [frontier_auction.cpp:1193-1208,1222-1277].

### 4.4 Joining, leaving and failing

- **Joining.** A robot becomes ready when its first `auction_data` arrives [frontier_auction.cpp:236]. Once `expected_robots` robots are ready, or `startup_grace_sec` has passed, it sets `from_round = current + 1 + join_delay_rounds` and announces it in its heartbeat [auction_rounds.hpp:191-201] [frontier_auction.cpp:300-305]. Peers expect its bids only from that round on [auction_rounds.hpp:156-166] [src/diffrobot_interfaces/msg/PeerHeartbeat.msg:5-10].
- **Leaving.** With no frontiers left, the auction publishes an empty `best_frontier` and immediately sends a heartbeat with `participating = false` [frontier_auction.cpp:360-373]. The goal sender then releases the claim and returns home [frontier_goal_sender.cpp:193-214].
- **Failing.** Peers drop a robot whose heartbeat has been silent for `heartbeat_timeout` [auction_rounds.hpp:183-189] [frontier_auction.cpp:296-299]. Its claims expire after `claim_timeout` [claim_coordination.hpp:444-451].

### 4.5 Alternative methods

`coordination_method: burgard` or `burgard_ig` keeps the rounds and heartbeats, but replaces the bidding with a greedy assignment that every robot computes from all `BurgardBid`s [frontier_auction.cpp:174-203] [src/multi_diffrobot_exploration/include/burgard_assignment.hpp:1-43]. Both need `multi_robot_aware: true` [frontier_auction.cpp:185]. With `multi_robot_aware: false`, each robot just sends its own best frontier, and its claims stay in its namespace [frontier_auction.cpp:238-256] [frontier_goal_sender.cpp:74-79].

---

## 5. Key parameters

Bare references such as `[:4]` are lines of `src/multi_diffrobot_exploration/config/explore_params.yaml`. Tolerances in cells are multiplied by `map_resolution` (0.05) [frontier_auction.cpp:668,785-786] [:3].

| Parameter | YAML | Code default if different | Meaning |
|---|---|---|---|
| `multi_robot_aware` | `true` [:4] | `false` [frontier_auction.cpp:41] | Coordination on/off |
| `coordination_method` | `"claims"` [:24] | | `claims` / `burgard` / `burgard_ig` |
| `same_centroid_checking_tolerance` | 15.0 cells [:7] | 30.0 [frontier_auction.cpp:46] | Bids on the same frontier |
| `active_frontier_broadcast_period` | 1.0 s [:8] | | Claim refresh period |
| `claim_timeout` / `claim_linger_sec` | 3.0 / 3.0 s [:11,19] | | Claim lifetime |
| `claim_inner_radius` / `claim_outer_radius` | 2.0 / 5.0 m [:14-15] | | Penalty region |
| `claim_unknown_cost` | 2.0 [:22] | 0.0 [frontier_selection.cpp:69] | Unknown space in claim regions |
| `local_processing_range` (detection) | 7.5 m [:35] | 20.0 [frontier_detection.cpp:47] | Local window size |
| `min_info_gain_cells` (detection) | 40.0 [:51] | | Noise filter |
| `compute_path_range` (selection) | 5.0 m [:56] | 15.0 [frontier_selection.cpp:42] | Nav2 path-cost range |
| `distance_weight` (selection) | 1.0 [:59] | 2.5 [frontier_selection.cpp:39] | Weight of travel cost |
| `hysteresis_factor` (selection) | 1.5 [:60] | 1.2 [frontier_selection.cpp:51] | Bonus for current target |
| `claim_penalty_m` (selection) | 4.0 m [:61] | | Claim penalty in metres |
| `round_period` / `bid_window` / `round_guard` | 2.0 / 0.8 / 0.2 s [:78-80] | | Round timing |
| `heartbeat_period` / `heartbeat_timeout` | 0.5 / 3.0 s [:82-83] | | Membership |
| `expected_robots` / `startup_grace_sec` | 0 / 10.0 s [:84-85] | | Startup wait |
| `missed_rounds_threshold` | 2 [:65] | | Waiting for missing bids |
| `empty_rounds_to_finish` | 2 [:86] | | End of exploration |
| `robot_proximity_tolerance` | 30.0 cells [:68] | 20.0 [frontier_auction.cpp:48] | Proximity suppression |
| `los_blocking_threshold` | 99.0 [:69] | 75.0 [frontier_auction.cpp:50] | Line-of-sight blocking cost |
| `blacklist_timeout_sec` (goal sender) | 30.0 s [:96] | 15.0 [frontier_goal_sender.cpp:33] | Failed-goal blacklist |
| `return_to_init` (goal sender) | `true` [:97] | `false` [frontier_goal_sender.cpp:34] | Drive home at the end |
| `msg_drop_prob`, `disconnect_*` | off [:25-29] | | Simulated message loss |

---

## 6. Build, simulate, evaluate

**Build** [README.md:41-46] [setup.sh:4-6] [build.sh:5-8]:
```bash
./setup.sh      # rosdep install
./build.sh      # colcon build (Debug, merge-install, symlink-install)
source install/setup.bash
export RMW_IMPLEMENTATION=rmw_zenoh_cpp
```
`./test.sh` runs `colcon test` [test.sh:4-6]. The C++ tests cover `burgard_assignment`, `message_loss` and `blacklist_strikes` [src/multi_diffrobot_exploration/CMakeLists.txt:64-72].

**Simulation**, one terminal per line [README.md:50-58]:
```bash
ros2 run rmw_zenoh_cpp rmw_zenohd
ros2 launch diffrobot_decentralized multi_diffrobot_simulation.launch.py
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot1
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot2
```
- By default the simulation loads world3 with `robot1` at (−2.25, 0) and `robot2` at (−2.25, 1) [multi_diffrobot_simulation.launch.py:146-150,185-186].
- Per robot it starts the spawn and bridge, `robot_state_publisher`, SLAM, Nav2, and a static `global_odom → odom` transform from the start pose [src/diffrobot_decentralized/launch/diffrobot_simulation.launch.py:113-143] [multi_diffrobot_simulation.launch.py:81-98].
- Useful arguments: `robots:=`, `world:=`, `headless:=True use_rviz:=False`, and `params_file:=` for exploration [README.md:62-79] [explore.launch.py:31-35].

**Evaluation**
- Ground truth comes from `sdf_to_gt`, and `gen_world` generates whole worlds [src/exploration_eval/README.md:6-62].
- `ros2 run exploration_eval run_batch <name|file> [--dry-run]` runs one simulation per combination of world, robot count, seed and method. Methods can override parameters [src/exploration_eval/experiments/world3_cmp_r3.yaml:2-11] [src/exploration_eval/README.md:134-158].
- Each run gets a fresh Zenoh router, the headless simulation, the metrics logger, and all robots' exploration started together. It ends when all robots are finished and home, or on a timeout or failure [src/exploration_eval/exploration_eval/run_batch.py:14-18,103-114]. Results go to `~/exploration_runs` [run_batch.py:74].
- A method can inject a robot crash with `failure: {robot, after_s}` [run_batch.py:20-31].
- `ros2 run exploration_eval analyze <batch folder(s)>` writes its report to `<first batch>/analysis/` [src/exploration_eval/README.md:162-184].

---

## 7. Known limitations and pitfalls

- **Parameter defaults.** Many code defaults differ from the YAML (Section 5). A node started without the YAML runs uncoordinated [frontier_auction.cpp:41].
- **Start poses and names.** Start poses must be the real start positions, and robot names must match `namespace:=` [README.md:62-73].
- **Exploration is started separately.** `diffrobot_simulation.launch.py` builds an exploration include but never adds it [diffrobot_simulation.launch.py:186-217].
- **Clocks must agree.** Rounds line up only if the clocks do. The auction warns when a peer's clock offset exceeds `round_guard` [frontier_auction.cpp:427-435].
- **Mixed clocks.** Some timers run on wall time while rounds run on sim time [frontier_detection.cpp:84-86] [frontier_goal_sender.cpp:80,85] [frontier_auction.cpp:140,152,165-172].
- **Hard-coded frames.** `map` and `base_footprint` are fixed in the code [frontier_selection.cpp:163] [frontier_detection.cpp:383] [frontier_goal_sender.cpp:97].
- **String tie breaks.** Robot IDs are compared as strings [frontier_auction.cpp:808] [claim_coordination.hpp:478].
- **Partial costmap.** Nav2 does not always send the full global costmap, which is why detection has a fallback [nav2_params.yaml:286] [frontier_detection.cpp:88-92].
- **Skipped scoring.** Selection skips new centroids while earlier path requests are still running [frontier_selection.cpp:192-196].
- **Fixed blacklist tolerance.** The goal sender's blacklist check uses a hard-coded 5-cell tolerance [frontier_goal_sender.cpp:463].
- **Leftover message.** `AuctionClock.msg` remains, but its node is commented out and heartbeats replace it [src/multi_diffrobot_exploration/CMakeLists.txt:39-40] [PeerHeartbeat.msg:1-3].
- **Loss and traffic.** Simulated loss leaves SLAM traffic untouched [src/multi_diffrobot_exploration/include/message_loss.hpp:4-8]. The logger's default "coordination" traffic group omits `/burgard_bids` [src/exploration_eval/exploration_eval/metrics_logger.py:49-54].
- **Router.** `run_batch` stops every running `rmw_zenohd`, including one started by hand. It also refuses to start while a `CHAIN_STOPPED` file exists [run_batch.py:14-17,43-45].
- **Missing experiment.** The evaluation README mentions `world3_smoke`, but no such experiment file exists [src/exploration_eval/README.md:129-130] [src/exploration_eval/experiments/].
- **Untested scheduler.** `auction_rounds.hpp` has no unit test [auction_rounds.hpp:26-27] [src/multi_diffrobot_exploration/CMakeLists.txt:64-72].
- **Placeholder metadata.** Several `package.xml` files still say `TODO` [src/multi_diffrobot_exploration/package.xml:6,8].
