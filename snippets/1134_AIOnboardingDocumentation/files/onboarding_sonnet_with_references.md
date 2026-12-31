# DACE onboarding

This guide is based on reading the repository; nothing in it was checked by building or running the system. References in square brackets are `file:line`, relative to the repository root.

## 1. What the system does

DACE (Decentralized Auction-based Coordinated Exploration) makes a team of ground robots explore an unknown building with no central coordinator [README.md:1-4]. Each robot maps, scores the *frontiers* (borders between known free and unknown space), and takes part in short auction rounds with its teammates; all robots apply the same rules to the bids [README.md:4-8] [src/multi_diffrobot_exploration/src/frontier_detection.cpp:478-526].

It runs on ROS 2 Kilted with Nav2, Gazebo Ionic, Ubuntu 24.04 and the Zenoh middleware [README.md:30-35]. The README says it was tested in simulation and on two real robots [README.md:9].

## 2. Packages

| Package | Contents |
|---|---|
| `multi_diffrobot_exploration` | Exploration and coordination nodes, shared headers, the parameter file and `explore.launch.py` [src/multi_diffrobot_exploration/CMakeLists.txt:28-46] [src/multi_diffrobot_exploration/CMakeLists.txt:75-78] |
| `diffrobot_interfaces` | Custom messages [src/diffrobot_interfaces/CMakeLists.txt:13-26] |
| `diffrobot_description` | Robot model: URDF/xacro, meshes, RViz files, launch files [src/diffrobot_description/CMakeLists.txt:26-29] |
| `diffrobot_decentralized` | Simulation launch files, worlds, Nav2 and Gazebo bridge configuration [src/diffrobot_decentralized/setup.py:12-18] |
| `exploration_eval` | Ground truth, world generator, metrics logger, batch runner, analysis [src/exploration_eval/setup.py:33-41] |
| `slam_toolbox` | Fork of the external slam_toolbox with decentralized multi-robot mapping, under its original LGPL license; not documented here [README.md:28] [README.md:104-106] |

The rest of the repository is Apache 2.0 [README.md:104].

## 3. Nodes, topics and data flow

### 3.1 What runs for one robot

Each robot lives in its own namespace, such as `robot1` [README.md:62-64]. The simulation launch starts, per robot: the Gazebo bridge and spawner, the robot state publisher, slam_toolbox, Nav2, a static `global_odom`→`odom` transform from the start pose, and a scan filter [src/diffrobot_decentralized/launch/diffrobot_simulation.launch.py:209-217] [src/diffrobot_decentralized/launch/multi_diffrobot_simulation.launch.py:81-112].

It does **not** start exploration: that action is defined but never added [src/diffrobot_decentralized/launch/diffrobot_simulation.launch.py:186-217]. You launch `explore.launch.py` per robot, which starts four nodes [src/multi_diffrobot_exploration/launch/explore.launch.py:34-76].

### 3.2 Pipeline

```
Nav2 global costmap
  -> frontier_detection   --centroids-->
  -> frontier_selection   --auction_data-->
  -> frontier_auction     --best_frontier-->     (bids/heartbeats with peers)
  -> frontier_goal_sender --navigate_to_pose--> Nav2
                          --/active_frontier--> all robots
```

Names without a leading `/` are per robot. The table below lists the main traffic; RViz marker topics are omitted.

| Node | Subscribes / calls | Publishes |
|---|---|---|
| `frontier_detection` | `global_costmap/costmap` and `_updates`, `get_costmap` service as start-up fallback, TF, claims [src/multi_diffrobot_exploration/src/frontier_detection.cpp:75-110] [src/multi_diffrobot_exploration/src/frontier_detection.cpp:141-144] | `centroids` (`FrontierData`) [src/multi_diffrobot_exploration/src/frontier_detection.cpp:82] |
| `frontier_selection` | `centroids`, costmap, claims, `compute_path_to_pose` action [src/multi_diffrobot_exploration/src/frontier_selection.cpp:107-127] | `auction_data` (`AuctionData`) [src/multi_diffrobot_exploration/src/frontier_selection.cpp:117] |
| `frontier_auction` | `auction_data`, `frontier_blacklist`, costmap, `/frontier_bids`, `/peer_heartbeat`, `/active_frontier` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:131-164] | `best_frontier` (`PoseStamped`), `/frontier_bids`, `/peer_heartbeat` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:133-134] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:162] |
| `frontier_goal_sender` | `best_frontier`, `navigate_to_pose` action [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:69-73] | `/active_frontier` (`ActiveFrontier`), `frontier_blacklist` (`PolygonStamped`) [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:78-83] |

With `multi_robot_aware: false`, claims use the per-robot `active_frontier` topic, and the auction node forwards its best usable frontier without bidding [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:74-79] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:238-256].

### 3.3 Messages

| Message | Fields |
|---|---|
| `FrontierData` | centroids, cluster sizes, information gains [src/diffrobot_interfaces/msg/FrontierData.msg:1-3] |
| `AuctionData` | frontiers sorted by score, scores, robot position [src/diffrobot_interfaces/msg/AuctionData.msg:1-3] |
| `FrontierBid` | robot id, frontier centroid, score, round id, robot position [src/diffrobot_interfaces/msg/FrontierBid.msg:1-5] |
| `PeerHeartbeat` | stamp, robot id, ready, participating, first bidding round, last abstained round [src/diffrobot_interfaces/msg/PeerHeartbeat.msg:5-10] |
| `ActiveFrontier` | header, robot id, target centroid [src/diffrobot_interfaces/msg/ActiveFrontier.msg:1-3]; an empty `frame_id` releases the claim [src/multi_diffrobot_exploration/include/claim_coordination.hpp:409-417] |
| `FrontierCosts`, `BurgardBid` | used only by the Burgard baseline [src/diffrobot_interfaces/msg/FrontierCosts.msg:1-2] [src/diffrobot_interfaces/msg/BurgardBid.msg:1-3] |

`AuctionClock` and `ExplorationMetrics` are also built [src/diffrobot_interfaces/CMakeLists.txt:14-17]; I found no C++ or Python code outside slam_toolbox that uses either message type. The central `auction_clock` node was replaced by heartbeats [src/diffrobot_interfaces/msg/PeerHeartbeat.msg:1-3].

### 3.4 How frontiers are found and scored

**Detection** collects frontier cells, clusters them, and drops clusters that are too small, have a centroid near lethal cells, or have too little information gain (unknown cells reached by rays from the centroid) [src/multi_diffrobot_exploration/src/frontier_detection.cpp:672-796] [src/multi_diffrobot_exploration/src/frontier_detection.cpp:919-957]. A frontier is published only after enough repeated observations [src/multi_diffrobot_exploration/src/frontier_detection.cpp:867-870] [src/multi_diffrobot_exploration/src/frontier_detection.cpp:967-979]. It scans a local window around the robot and switches to the whole map when no frontier is available there [src/multi_diffrobot_exploration/src/frontier_detection.cpp:395-417] [src/multi_diffrobot_exploration/src/frontier_detection.cpp:1039-1048].

**Selection** computes a path cost: the Nav2 `FrontierScorer` planner for frontiers within `compute_path_range`, otherwise straight-line distance times `correction_factor` [src/multi_diffrobot_exploration/src/frontier_selection.cpp:255-287]. The score is [src/multi_diffrobot_exploration/src/frontier_selection.cpp:387] [src/multi_diffrobot_exploration/src/frontier_selection.cpp:454-457]:

`score = area^info_gain_weight · exp(-distance_weight · cost) · 1e6`

where `area` is the information gain in m². Claim penalties add metres to `cost`, and the robot's own current target gets a `hysteresis_factor` bonus [src/multi_diffrobot_exploration/src/frontier_selection.cpp:371-409].

**Goal sending.** A new goal within 0.1 m of the current one is ignored [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:129-133] [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:558-569]. An aborted goal with a nonzero error code is blacklisted; TF errors only after several in a row [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:394-437].

### 3.5 Other pieces

- `max_range_scan_filter` turns no-return beams into capped readings on `scan_filtered` [src/multi_diffrobot_exploration/src/max_range_scan_filter.cpp:33-49]; Nav2 uses that topic for clearing only, not marking [src/diffrobot_decentralized/config/nav2_params.yaml:269-273].
- `exploration_boundary_publisher` publishes a rectangle (from parameters or two RViz clicks) on `/exploration_boundary` [src/multi_diffrobot_exploration/src/exploration_boundary_publisher.cpp:15-61]. Detection uses it only if `use_bounding_rectangle` is true [src/multi_diffrobot_exploration/src/frontier_detection.cpp:113-124].
- slam_toolbox shares scans on `/localized_scan` by default and also exchanges peer poses [src/slam_toolbox/src/slam_toolbox_decentralized_multirobot.cpp:50] [src/slam_toolbox/src/slam_toolbox_decentralized_multirobot.cpp:108-110].

## 4. Coordination

Two mechanisms work together: **claims** (long-lived: "I am heading there") and **auction rounds** (who gets what now).

### 4.1 Claims

The goal sender broadcasts the robot's current target on `/active_frontier` every `active_frontier_broadcast_period`, and an empty claim when it has none [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:356-370].

- A claim covers an area measured by travel distance through the costmap, stopping at doorways, so a frontier behind a wall is not penalised [src/multi_diffrobot_exploration/include/claim_coordination.hpp:10-14].
- When two claims are in the same area, the older one has priority (near-ties go to the higher robot id) and the other robot takes the penalty. Without a conflict, each avoids the other's area [src/multi_diffrobot_exploration/include/claim_coordination.hpp:473-479] [src/multi_diffrobot_exploration/include/claim_coordination.hpp:561-575].
- A released claim lingers for a few seconds [src/multi_diffrobot_exploration/include/claim_coordination.hpp:21-23]. An unrefreshed one times out [src/multi_diffrobot_exploration/include/claim_coordination.hpp:442-452].
- In the auction node, another robot's claimed frontier also goes on a local blacklist, so this robot does not bid on it [src/multi_diffrobot_exploration/src/frontier_auction.cpp:1250-1276] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:262-267].

### 4.2 Rounds

There is no auctioneer. Every robot computes `round = floor(t / round_period)` from the shared clock [src/multi_diffrobot_exploration/include/auction_rounds.hpp:59-69]. With defaults, a round lasts 2.0 s, bidding may start in the first 0.8 s, and the deadline is at 1.0 s [src/multi_diffrobot_exploration/config/explore_params.yaml:78-80].

1. **Start of round.** Old bids are discarded and the end-of-exploration condition is checked [src/multi_diffrobot_exploration/src/frontier_auction.cpp:345-379].
2. **Bid.** The robot snapshots its ranked list and bids on the first frontier that is not globally blacklisted, locally blacklisted or deferred [src/multi_diffrobot_exploration/src/frontier_auction.cpp:391-399] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:258-277]. The bid is republished every 200 ms until the round ends [src/multi_diffrobot_exploration/src/frontier_auction.cpp:152] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:488-504].
3. **Abstain.** A robot with nothing to bid on, or that missed the bid window, says so in a heartbeat so peers need not wait [src/multi_diffrobot_exploration/src/frontier_auction.cpp:401-405] [src/multi_diffrobot_exploration/include/auction_rounds.hpp:133-140] [src/multi_diffrobot_exploration/include/auction_rounds.hpp:229-232].
4. **Close.** The round is evaluated as soon as every expected robot has bid or abstained, or at the deadline [src/multi_diffrobot_exploration/include/auction_rounds.hpp:235-249].
5. **Missing bids.** In the first consecutive round with a missing bid, the robot skips evaluation; in the second (default threshold) it evaluates with what it has [src/multi_diffrobot_exploration/src/frontier_auction.cpp:529-544].
6. **Group.** Bids whose centroids are within `same_centroid_checking_tolerance` in x and y of a group's first bid form one group [src/multi_diffrobot_exploration/src/frontier_auction.cpp:568-591] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:780-788].
7. **Win.** In each group the highest score wins; ties go to the higher robot id [src/multi_diffrobot_exploration/src/frontier_auction.cpp:800-810].
8. **Proximity suppression.** A winner holds back if a robot outside its group is within `robot_proximity_tolerance` of the frontier, clearly closer, and in line of sight [src/multi_diffrobot_exploration/src/frontier_auction.cpp:668-705]. After 3 consecutive suppressions (default) this is bypassed [src/multi_diffrobot_exploration/src/frontier_auction.cpp:660-666].
9. **Claim deferral.** A winner also sits out if a higher-priority winner of another group is within `claim_conflict_radius` by travel distance. Priority: continuing its current target, then score, then robot id. It then skips that frontier for `deferral_hold_sec` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:1026-1082]. A safety limit stops endless deferral to a robot that never claims anything [src/multi_diffrobot_exploration/src/frontier_auction.cpp:1059-1074].
10. **Result.** A winner publishes `best_frontier` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:840-843]. A loser blacklists its group's winning frontier locally. Bidders also blacklist the winners of other groups, unless such a winner looks proximity-suppressed [src/multi_diffrobot_exploration/src/frontier_auction.cpp:618-627] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:844-854]. They bid on something else next round.

A local blacklist entry expires after three broadcast periods without a refreshing claim, or after `auction_blacklist_timeout` at most [src/multi_diffrobot_exploration/src/frontier_auction.cpp:1193-1201].

### 4.3 Joining, leaving, failing

- **Join.** A robot is *ready* once it receives `auction_data` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:236]. It can optionally wait for `expected_robots` (at most `startup_grace_sec`), then announces a first bidding round `1 + join_delay_rounds` rounds ahead [src/multi_diffrobot_exploration/include/auction_rounds.hpp:191-201]. Peers expect its bids from that round [src/multi_diffrobot_exploration/include/auction_rounds.hpp:158-166].
- **Finish.** After `empty_rounds_to_finish` rounds with an empty frontier list, the robot sends an empty `best_frontier`, stops bidding and reports `participating: false` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:360-373] [src/multi_diffrobot_exploration/include/auction_rounds.hpp:120-127]. The goal sender releases its claim and, if `return_to_init`, drives back to the start [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:193-213].
- **Fail.** A peer silent for `heartbeat_timeout` is dropped [src/multi_diffrobot_exploration/include/auction_rounds.hpp:183-189]; its claim expires through `claim_timeout` [src/multi_diffrobot_exploration/include/claim_coordination.hpp:448-450]. If its heartbeats return, it is tracked again [src/multi_diffrobot_exploration/include/auction_rounds.hpp:143-148].

### 4.4 Baseline and fault injection

`coordination_method` selects `claims` (default), `burgard` (greedy assignment after Burgard et al. 2005) or `burgard_ig` (the same with DACE's scores) [src/multi_diffrobot_exploration/config/explore_params.yaml:24] [src/multi_diffrobot_exploration/include/burgard_assignment.hpp:2-37]. Message loss and disconnection can be simulated; SLAM traffic is not filtered [src/multi_diffrobot_exploration/include/message_loss.hpp:2-8].

## 5. Important parameters

All are in `src/multi_diffrobot_exploration/config/explore_params.yaml`; pass another file with `params_file:=` [src/multi_diffrobot_exploration/launch/explore.launch.py:31-32]. The values below are from that file. Fallback defaults in the C++ code often differ, for example `distance_weight` 2.5 and `compute_path_range` 15.0 [src/multi_diffrobot_exploration/src/frontier_selection.cpp:39-43].

Tolerances marked "cells" are multiplied by `map_resolution` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:668] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:785].

| Parameter | Value | Meaning and source |
|---|---|---|
| `multi_robot_aware` | true | Coordinate [src/multi_diffrobot_exploration/config/explore_params.yaml:4] |
| `use_sim_time` | true | Use the simulation clock [src/multi_diffrobot_exploration/config/explore_params.yaml:5] |
| `map_resolution` | 0.05 m | Metres per cell [src/multi_diffrobot_exploration/config/explore_params.yaml:3] |
| `same_centroid_checking_tolerance` | 15 cells | Two centroids count as the same frontier [src/multi_diffrobot_exploration/config/explore_params.yaml:7] |
| `local_blacklist_checking_tolerance` | 20 cells | Match radius for claimed or lost frontiers [src/multi_diffrobot_exploration/config/explore_params.yaml:9] |
| `claim_timeout` / `claim_linger_sec` | 3.0 / 3.0 s | Unrefreshed claim expiry / released claim hold [src/multi_diffrobot_exploration/config/explore_params.yaml:11] [src/multi_diffrobot_exploration/config/explore_params.yaml:19] |
| `claim_inner_radius` / `claim_outer_radius` | 2.0 / 5.0 m | Full penalty / fades to zero [src/multi_diffrobot_exploration/config/explore_params.yaml:14-15] |
| `claim_penalty_m` | 4.0 m | Extra path cost at full penalty [src/multi_diffrobot_exploration/config/explore_params.yaml:61] |
| `local_processing_range` | 7.5 m | Local window width [src/multi_diffrobot_exploration/config/explore_params.yaml:35] |
| `processing_frequency` | 1.5 Hz | Detection rate [src/multi_diffrobot_exploration/config/explore_params.yaml:36] |
| `min_frontier_size` | 10 cells | Smallest cluster kept [src/multi_diffrobot_exploration/config/explore_params.yaml:34] |
| `min_info_gain_cells` | 40 | Minimum unknown cells behind a frontier [src/multi_diffrobot_exploration/config/explore_params.yaml:51] |
| `compute_path_range` / `correction_factor` | 5.0 m / 1.5 | Planner range / straight-line multiplier [src/multi_diffrobot_exploration/config/explore_params.yaml:56-57] |
| `info_gain_weight` / `distance_weight` | 1.0 / 1.0 | Score weights [src/multi_diffrobot_exploration/config/explore_params.yaml:58-59] |
| `hysteresis_factor` | 1.5 | Bonus for the current target [src/multi_diffrobot_exploration/config/explore_params.yaml:60] |
| `round_period` / `bid_window` / `round_guard` | 2.0 / 0.8 / 0.2 s | Round timing [src/multi_diffrobot_exploration/config/explore_params.yaml:78-80] |
| `heartbeat_period` / `heartbeat_timeout` | 0.5 / 3.0 s | Send interval / peer dropped after silence [src/multi_diffrobot_exploration/config/explore_params.yaml:82-83] |
| `missed_rounds_threshold` | 2 | Rounds with missing bids before going ahead [src/multi_diffrobot_exploration/config/explore_params.yaml:65] |
| `robot_proximity_tolerance` | 30 cells | Proximity suppression distance [src/multi_diffrobot_exploration/config/explore_params.yaml:68] |
| `claim_conflict_radius` | 3.5 m | Same-round deferral distance [src/multi_diffrobot_exploration/config/explore_params.yaml:74] |
| `auction_blacklist_timeout` | 30 s | Longest life of a local blacklist entry [src/multi_diffrobot_exploration/config/explore_params.yaml:67] |
| `expected_robots` / `empty_rounds_to_finish` | 0 / 2 | Startup wait (0 = none) / empty rounds before finishing [src/multi_diffrobot_exploration/config/explore_params.yaml:84-86] |
| `blacklist_timeout_sec` / `return_to_init` | 30 s / true | Failed-goal blacklist time / drive home at the end [src/multi_diffrobot_exploration/config/explore_params.yaml:96-97] |

Round timing must satisfy `bid_window + round_guard < round_period`, or the auction node refuses to start [src/multi_diffrobot_exploration/src/frontier_auction.cpp:122-127].

## 6. Build, simulate, evaluate

### 6.1 Build and test

The `.devcontainer` directory provides Kilted, Nav2, ros_gz and Zenoh, and sets `RMW_IMPLEMENTATION` [.devcontainer/Dockerfile:133-143] [.devcontainer/devcontainer.json:30].

```bash
./setup.sh                     # rosdep install, uses sudo
./build.sh                     # colcon build (Debug, merge + symlink install)
source install/setup.bash
export RMW_IMPLEMENTATION=rmw_zenoh_cpp
./test.sh                      # colcon test and results
```

[setup.sh:4-6] [build.sh:5-10] [README.md:41-46] [test.sh:4-6]

### 6.2 Run a simulation

Use a separate, sourced terminal for each command [README.md:50-58]:

```bash
ros2 run rmw_zenoh_cpp rmw_zenohd
ros2 launch diffrobot_decentralized multi_diffrobot_simulation.launch.py
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot1
ros2 launch multi_diffrobot_exploration explore.launch.py namespace:=robot2
```

The default is two robots in `world3_multi_room_complex` [src/diffrobot_decentralized/launch/multi_diffrobot_simulation.launch.py:146-190]. Options: `world:=<sdf path>`, `robots:=...`, `headless:=True`, `use_rviz:=False` [README.md:66-76]. The other worlds are `world4_hospital_ward`, `world5_university_floor` and `world6_warehouse` [src/exploration_eval/README.md:56-60].

### 6.3 Run an evaluation

```bash
ros2 run exploration_eval run_batch world3_cmp_r3 --dry-run   # inspect first
ros2 run exploration_eval run_batch world3_cmp_r3
ros2 run exploration_eval analyze ~/exploration_runs/<batch folder>
```

[src/exploration_eval/exploration_eval/run_batch.py:830-832] [README.md:86-89]

`world3_cmp_r3` is large: three methods × 20 seeds, so 60 runs of up to 1800 simulated seconds each [src/exploration_eval/experiments/world3_cmp_r3.yaml:2-9] [src/exploration_eval/exploration_eval/run_batch.py:171-176]. For a first try, copy the file, reduce `seeds`, and pass its path [src/exploration_eval/exploration_eval/run_batch.py:134-136].

Each run starts the simulation headless, waits for Nav2, starts the logger and all explorations, and stops everything when the robots are home, on timeout, or on failure [src/exploration_eval/README.md:137-143]. Results include `summary.json` and `timeseries.csv` per run and `runs.csv` per batch [src/exploration_eval/README.md:87-90] [src/exploration_eval/README.md:149]. The analysis writes `report.md`, tables and figures [src/exploration_eval/README.md:180-182].

To record metrics for a manual run, use `ros2 launch exploration_eval metrics_logger.launch.py world:=world3_multi_room_complex` [src/exploration_eval/README.md:77-86].

## 7. Known limitations and pitfalls

Items marked *(inferred)* are my reading of the code and have not been reproduced.

**Setup and operation**

- `run_batch` by default kills every running Zenoh router, and before each run kills processes matching Gazebo, Nav2, slam_toolbox and related patterns. Do not use it beside other ROS work [src/exploration_eval/exploration_eval/run_batch.py:14-18] [src/exploration_eval/exploration_eval/run_batch.py:100-102] [src/exploration_eval/exploration_eval/run_batch.py:389-397].
- It stops the batch chain below 6 GB of available memory or after two consecutive failed runs, and leaves a `CHAIN_STOPPED` file that you must delete [src/exploration_eval/exploration_eval/run_batch.py:37-45] [src/exploration_eval/exploration_eval/run_batch.py:98-99].
- The evaluation README mentions a `world3_smoke` experiment [src/exploration_eval/README.md:129-130], but `src/exploration_eval/experiments/` has no such file.
- `diffrobot_decentralized` declares few of the packages its launch files use (for example not slam_toolbox or ros_gz_sim), so `setup.sh` alone may not install everything *(inferred)* [src/diffrobot_decentralized/package.xml:10-22] [src/diffrobot_decentralized/launch/diffrobot_simulation.launch.py:21] [src/diffrobot_decentralized/launch/spawn.launch.py:65-66].

**Coordination assumptions**

- Robots exchange raw map coordinates, so their map frames must coincide. Start poses given to the simulation must be the real ones [README.md:72-73] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:783-787].
- Clocks must agree. On real robots use synchronized time; a warning appears when the apparent offset exceeds `round_guard` [src/multi_diffrobot_exploration/include/auction_rounds.hpp:6-7] [src/multi_diffrobot_exploration/src/frontier_auction.cpp:427-435].
- I found no launch file for real robots; the provided launch and parameter files default to simulation time [src/diffrobot_decentralized/launch/nav2.launch.py:21-25] [src/multi_diffrobot_exploration/config/explore_params.yaml:5].
- Finishing is permanent for the running node [src/multi_diffrobot_exploration/include/auction_rounds.hpp:112] [src/multi_diffrobot_exploration/include/auction_rounds.hpp:193]. The check does not require that the robot ever saw a frontier, so a slow start could end exploration immediately *(inferred)* [src/multi_diffrobot_exploration/src/frontier_auction.cpp:359-374].

**Code behaviour to watch**

- Claim broadcasts use a wall-clock timer while claim expiry uses node (sim) time. A simulation much faster than real time could expire live claims *(inferred)* [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:80] [src/multi_diffrobot_exploration/include/claim_coordination.hpp:449].
- Selection skips a new cycle only while path requests are still *queued*. With the last request in flight, a new cycle can clear the results and then receive the stale one *(inferred)* [src/multi_diffrobot_exploration/src/frontier_selection.cpp:192-200] [src/multi_diffrobot_exploration/src/frontier_selection.cpp:273-278].
- On Ctrl+C the goal sender does not cancel the Nav2 goal once ROS has shut down, so a robot may keep driving *(inferred consequence)* [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:172-177].
- The line-of-sight test indexes the costmap using the `map_resolution` parameter, not the costmap's own resolution. Keep them equal [src/multi_diffrobot_exploration/src/frontier_auction.cpp:717-720].
- The goal sender's blacklist tolerance is hard-coded to 5 cells [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:461-470].
- Unit tests in the C++ package cover Burgard assignment, message loss and blacklist strikes only, not the round scheduler or claims [src/multi_diffrobot_exploration/CMakeLists.txt:64-72].

## Where to start reading

`auction_rounds.hpp` (short, no ROS types), then `claim_coordination.hpp`, then `frontier_auction.cpp` [src/multi_diffrobot_exploration/include/auction_rounds.hpp:26-27] [src/multi_diffrobot_exploration/include/claim_coordination.hpp:1-4].
