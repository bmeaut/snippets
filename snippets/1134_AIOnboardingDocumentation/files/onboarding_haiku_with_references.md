# DACE onboarding guide

This guide is for an engineer who has not seen the DACE code before. Every technical statement has a reference in square brackets: the repository file and, where possible, the line number. Line numbers refer to the repository as it is now.

## 1. What the system does

DACE (Decentralized Auction-based Coordinated Exploration) lets a team of ROS 2 ground robots explore an unknown building together, with no central coordinator [README.md:1-7]. Each robot maps the building, picks the frontier it values most, and takes part in short auction rounds. Every robot applies the same rules to the same bids, so the team agrees on who goes where [README.md:5-7]. The stack targets ROS 2 Kilted with Nav2 and the Zenoh middleware [README.md:32-35]. The README reports tests in simulation and on two real robots [README.md:9].

Two features matter before you read the code. Claims keep robots in separate rooms by using geodesic distance [README.md:14]. A Burgard et al. baseline can be switched on for comparison [src/multi_diffrobot_exploration/config/explore_params.yaml:24].

## 2. Packages

| Package | Build type | Contents |
|---|---|---|
| `multi_diffrobot_exploration` | ament_cmake | The six nodes, header-only libraries, the parameter file and `explore.launch.py` [src/multi_diffrobot_exploration/CMakeLists.txt:63-81]. Three C++ unit tests [src/multi_diffrobot_exploration/CMakeLists.txt:100-107]. |
| `diffrobot_interfaces` | ament_cmake | Nine message definitions [src/diffrobot_interfaces/CMakeLists.txt:15-21]. |
| `diffrobot_description` | ament_cmake | Robot model: xacro and URDF files, a mesh, RViz configs [src/diffrobot_description/urdf/diffrobot.xacro]. Its README is still the template [src/diffrobot_description/README.md:3]. |
| `diffrobot_decentralized` | ament_python | Simulation launch files, Nav2 parameters, Gazebo bridge config and four SDF worlds [src/diffrobot_decentralized/package.xml; src/diffrobot_decentralized/worlds]. |
| `exploration_eval` | ament_python | Ground truth from SDF, world generator, metrics logger, batch runner and analysis [src/exploration_eval/setup.py:33-42]. It holds 37 experiment files [src/exploration_eval/experiments]. |
| `slam_toolbox` | ament_cmake | A fork of slam_toolbox with decentralized multi-robot mapping, under LGPL [README.md:104-106; src/slam_toolbox/docs/decentralized_multi_robot_slam.md]. This guide does not cover its internals. |

## 3. Nodes, topics and data flow

`explore.launch.py` starts four nodes per robot, all in that robot's namespace [src/multi_diffrobot_exploration/launch/explore.launch.py:38-79]. The namespace is the robot's identity, because each node takes its `robot_id` from it [src/multi_diffrobot_exploration/src/frontier_auction.cpp:154-155].

- **frontier_detection** reads the Nav2 global costmap and its `_updates` topic. It finds and clusters frontier cells, computes centroids and information gain, and tracks them. It publishes only confirmed frontiers [src/multi_diffrobot_exploration/src/frontier_detection.cpp:79-86, 959-969].
- **frontier_selection** asks Nav2 for path lengths through the `compute_path_to_pose` action with the planner `FrontierScorer`. It scores each frontier and publishes the sorted list [src/multi_diffrobot_exploration/src/frontier_selection.cpp:127, 287, 350-431].
- **frontier_auction** runs the rounds. It bids, collects bids and heartbeats, evaluates, and publishes the winner [src/multi_diffrobot_exploration/src/frontier_auction.cpp:131-164].
- **frontier_goal_sender** sends the winner as a NavigateToPose goal, publishes the robot's claim, and keeps the failure blacklist [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:69-85].

| Topic | Message | Publisher → subscriber | Name |
|---|---|---|---|
| `/frontier_bids` | FrontierBid | auction → every auction [src/multi_diffrobot_exploration/src/frontier_auction.cpp:134-136] | absolute, shared |
| `/peer_heartbeat` | PeerHeartbeat | auction → every auction [src/multi_diffrobot_exploration/src/frontier_auction.cpp:162-164] | absolute, shared |
| `/active_frontier` | ActiveFrontier | goal sender → auction, detection, selection [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:78-79] | absolute, shared |
| `/burgard_bids` | BurgardBid | auction → auction, Burgard mode only [src/multi_diffrobot_exploration/src/frontier_auction.cpp:194-196] | absolute, shared |
| `centroids` | FrontierData | detection → selection [src/multi_diffrobot_exploration/src/frontier_detection.cpp:82; src/multi_diffrobot_exploration/src/frontier_selection.cpp:114-116] | namespace |
| `auction_data` | AuctionData | selection → auction [src/multi_diffrobot_exploration/src/frontier_selection.cpp:117; src/multi_diffrobot_exploration/src/frontier_auction.cpp:131-132] | namespace |
| `best_frontier` | PoseStamped | auction → goal sender [src/multi_diffrobot_exploration/src/frontier_auction.cpp:133; src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:71-73] | namespace |
| `frontier_blacklist` | PolygonStamped | goal sender → auction [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:83; src/multi_diffrobot_exploration/src/frontier_auction.cpp:137-138] | namespace |

The flow for one robot is: costmap → detection → selection → auction → goal sender → Nav2 → costmap. The claim is the loop that links robots. The goal sender publishes it every second [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:80, 356-370], and detection, selection and auction all read it.

Two other nodes exist. `max_range_scan_filter` is started by the simulation, not by `explore.launch.py` [src/diffrobot_decentralized/launch/multi_diffrobot_simulation.launch.py:100-112]. `exploration_boundary_publisher` is needed only when `use_bounding_rectangle` is true, and it is false by default [src/multi_diffrobot_exploration/config/explore_params.yaml:37; src/multi_diffrobot_exploration/src/frontier_detection.cpp:116-124].

## 4. How the auction works

**4.1 Rounds come from the clock.** A round is 2.0 s long, and a robot's round is `floor(t / round_period)` [src/multi_diffrobot_exploration/include/auction_rounds.hpp:59-65; src/multi_diffrobot_exploration/config/explore_params.yaml:78]. Bids are allowed in the first 0.8 s, and the deadline is at 1.0 s, which is bid window plus guard [src/multi_diffrobot_exploration/include/auction_rounds.hpp:66-67; src/multi_diffrobot_exploration/config/explore_params.yaml:79-80]. No clock messages are sent. Each robot reads the same clock, which is sim time in simulation and chrony-synced time on real robots [src/multi_diffrobot_exploration/include/auction_rounds.hpp:4-7]. A tick runs every 50 ms [src/multi_diffrobot_exploration/src/frontier_auction.cpp:167-169].

**4.2 Joining.** A robot becomes ready when it gets its first AuctionData [src/multi_diffrobot_exploration/src/frontier_auction.cpp:236]. With `expected_robots: 0` it starts at once. Otherwise it waits for that many ready robots, up to `startup_grace_sec` of 10 s [src/multi_diffrobot_exploration/include/auction_rounds.hpp:193-196; src/multi_diffrobot_exploration/config/explore_params.yaml:84-85]. On start it sets `from_round` to the current round plus 1 plus `join_delay_rounds`, which is current + 2 by default [src/multi_diffrobot_exploration/include/auction_rounds.hpp:198; src/multi_diffrobot_exploration/config/explore_params.yaml:81]. Peers expect its bids only from that round [src/multi_diffrobot_exploration/include/auction_rounds.hpp:158-166]. Robots can join and leave at any time [src/multi_diffrobot_exploration/include/auction_rounds.hpp:19-24].

**4.3 Bidding.** At round start the robot takes a snapshot of its ranked frontiers. It bids on the first one that is not globally blacklisted, not locally blacklisted and not deferred [src/multi_diffrobot_exploration/src/frontier_auction.cpp:381-406, 258-277]. A bid holds the frontier, the score and the robot's position [src/multi_diffrobot_exploration/src/frontier_auction.cpp:475-480]. It is republished every 200 ms until the round ends [src/multi_diffrobot_exploration/src/frontier_auction.cpp:152, 488-504]. A robot with nothing to bid on, or one that missed the window, abstains. The abstention goes out in its heartbeat so peers do not wait for it [src/multi_diffrobot_exploration/src/frontier_auction.cpp:387-388, 400-405; src/multi_diffrobot_exploration/include/auction_rounds.hpp:229-232]. The score is the utility (unknown area behind the frontier, in m²) raised to `info_gain_weight`, times `exp(-distance_weight × cost)`, scaled by 1e6. The cost is path length plus any claim penalty [src/multi_diffrobot_exploration/src/frontier_selection.cpp:371-387, 454-457]. A robot's current target is multiplied by `hysteresis_factor` [src/multi_diffrobot_exploration/src/frontier_selection.cpp:396-409].

**4.4 Closing a round.** A round closes early once every expected robot has bid or abstained, and otherwise closes at the deadline [src/multi_diffrobot_exploration/include/auction_rounds.hpp:235-249]. At the deadline, a round with missing bids is skipped the first time. After `missed_rounds_threshold` (2) consecutive such rounds, the robot evaluates with the bids it has [src/multi_diffrobot_exploration/src/frontier_auction.cpp:529-544; src/multi_diffrobot_exploration/config/explore_params.yaml:65].

**4.5 Evaluating.** Every robot runs the same evaluation on the same bids. Bids for the same frontier form a group, when their centroids are within 15 cells (0.75 m) [src/multi_diffrobot_exploration/src/frontier_auction.cpp:568-591, 780-788; src/multi_diffrobot_exploration/config/explore_params.yaml:7]. The highest score wins a group. A tie goes to the larger `robot_id` string [src/multi_diffrobot_exploration/src/frontier_auction.cpp:790-812]. If my bid wins its group alone, it wins outright [src/multi_diffrobot_exploration/src/frontier_auction.cpp:632-643]. Two checks can still hold it back:

- **Proximity.** If another robot is within 30 cells (1.5 m) of my frontier, is at least 1.2 times closer, and has a clear line of sight, I back off. This is capped at 3 consecutive suppressions [src/multi_diffrobot_exploration/src/frontier_auction.cpp:654-707, 660-666; src/multi_diffrobot_exploration/config/explore_params.yaml:68-72].
- **Claim deferral.** If my frontier lies within 3.5 m geodesic of a winner who has priority, I sit out the round and skip that frontier for 3 s. A safety valve stops this after 4 deferrals to a robot with no claim [src/multi_diffrobot_exploration/src/frontier_auction.cpp:1043-1085; src/multi_diffrobot_exploration/config/explore_params.yaml:73-76].

When another robot wins a group that contains my bid, or a group I am not in, I blacklist that winner's frontier locally, so I do not pick it next time [src/multi_diffrobot_exploration/src/frontier_auction.cpp:612-623, 846-855]. The entry is removed when the winner's claim moves away, when no refresh arrives for 3 s, or after 30 s [src/multi_diffrobot_exploration/src/frontier_auction.cpp:1193-1201, 1257-1265; src/multi_diffrobot_exploration/config/explore_params.yaml:67]. A robot that wins sends the frontier to its goal sender [src/multi_diffrobot_exploration/src/frontier_auction.cpp:840-843].

**4.6 Claims outside the auction.** Selection adds up to `claim_penalty_m` (4 m) of extra cost to a frontier inside the geodesic area of a claim the robot yields to [src/multi_diffrobot_exploration/src/frontier_selection.cpp:371-383; src/multi_diffrobot_exploration/config/explore_params.yaml:61]. The penalty weight is 1 within 2 m and fades to 0 at 5 m [src/multi_diffrobot_exploration/include/claim_coordination.hpp:175-180]. The strongest claim counts, not the sum [src/multi_diffrobot_exploration/include/claim_coordination.hpp:579-594]. When two claims lie in the same area, the older one keeps it. Within 0.5 s they tie, and the larger `robot_id` wins [src/multi_diffrobot_exploration/include/claim_coordination.hpp:473-483]. A released claim lingers for 3 s, and an unrefreshed claim is dropped after 3 s [src/multi_diffrobot_exploration/config/explore_params.yaml:11, 19; src/multi_diffrobot_exploration/include/claim_coordination.hpp:404-416, 444-452].

**4.7 Leaving cleanly.** When no frontiers remain for `empty_rounds_to_finish` (2) rounds, the robot stops bidding [src/multi_diffrobot_exploration/src/frontier_auction.cpp:359-378]. It sends `participating: false` in its heartbeat, and peers stop expecting it [src/multi_diffrobot_exploration/src/frontier_auction.cpp:368-371; src/multi_diffrobot_exploration/include/auction_rounds.hpp:115]. It also publishes an empty frame on `best_frontier` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:365-368]. The goal sender then releases its claim and, if `return_to_init` is true, drives back to its start pose [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:193-213, 224-244; src/multi_diffrobot_exploration/config/explore_params.yaml:97].

**4.8 Failures.** Silence for `heartbeat_timeout` (3 s) drops a peer, which then stops being expected [src/multi_diffrobot_exploration/include/auction_rounds.hpp:183-189; src/multi_diffrobot_exploration/config/explore_params.yaml:83]. Until then its missing bids cost skipped rounds, as in 4.4 [src/multi_diffrobot_exploration/src/frontier_auction.cpp:529-544]. A node that misses a round's bid window abstains, and a round it is still bidding in when its tick stalls is dropped [src/multi_diffrobot_exploration/include/auction_rounds.hpp:204-208, 229-232; src/multi_diffrobot_exploration/src/frontier_auction.cpp:306-311]. A goal Nav2 rejects releases the claim [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:325-332]. An aborted goal blacklists its frontier [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:427-435]. TF errors are retried three times first [src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:408-414]. Simulated message loss is available for robustness tests and is off by default [src/multi_diffrobot_exploration/include/message_loss.hpp:4-8; src/multi_diffrobot_exploration/config/explore_params.yaml:25-29].

The Burgard modes (`coordination_method: burgard` or `burgard_ig`) keep the same rounds and heartbeats. They replace bidding with a greedy assignment that every robot computes from the same bids [src/multi_diffrobot_exploration/include/burgard_assignment.hpp:1-26; src/multi_diffrobot_exploration/src/frontier_auction.cpp:176-185, 869-1008]. They exist for comparisons, and `claims` is the default.

## 5. Important parameters

Values are from `explore_params.yaml`, which the launch file loads [src/multi_diffrobot_exploration/launch/explore.launch.py:31-35]. The code default is shown separately, because it differs for many parameters (see section 7).

| Parameter | YAML | Code default | Reference |
|---|---|---|---|
| `round_period` | 2.0 s | 2.0 | explore_params.yaml:78; frontier_auction.cpp:102 |
| `bid_window` | 0.8 s | 0.8 | explore_params.yaml:79; frontier_auction.cpp:103 |
| `round_guard` | 0.2 s | 0.2 | explore_params.yaml:80; frontier_auction.cpp:104 |
| `join_delay_rounds` | 1 | 1 | explore_params.yaml:81; frontier_auction.cpp:105 |
| `heartbeat_timeout` | 3.0 s | 3.0 | explore_params.yaml:83; frontier_auction.cpp:107 |
| `expected_robots` | 0 | 0 | explore_params.yaml:84; frontier_auction.cpp:108 |
| `missed_rounds_threshold` | 2 | 2 | explore_params.yaml:65; frontier_auction.cpp:43 |
| `empty_rounds_to_finish` | 2 | 2 | explore_params.yaml:86; frontier_auction.cpp:110 |
| `claim_timeout` | 3.0 s | 3.0 | explore_params.yaml:11; frontier_auction.cpp:80 |
| `claim_linger_sec` | 3.0 s | 3.0 | explore_params.yaml:19; frontier_auction.cpp:86 |
| `distance_weight` | 1.0 | 2.5 | explore_params.yaml:59; frontier_selection.cpp:39 |
| `hysteresis_factor` | 1.5 | 1.2 | explore_params.yaml:60; frontier_selection.cpp:51 |
| `compute_path_range` | 5.0 m | 15.0 | explore_params.yaml:56; frontier_selection.cpp:42 |
| `correction_factor` | 1.5 | 1.2 | explore_params.yaml:57; frontier_selection.cpp:45 |
| `claim_penalty_m` | 4.0 m | 4.0 | explore_params.yaml:61; frontier_selection.cpp:57 |
| `min_info_gain_cells` | 40.0 | 40.0 | explore_params.yaml:51; frontier_detection.cpp:196 |
| `processing_frequency` | 1.5 Hz | 1.0 | explore_params.yaml:36; frontier_detection.cpp:48 |
| `coordination_method` | claims | claims | explore_params.yaml:24; frontier_auction.cpp:176 |

## 6. Build, simulate, evaluate

**Build.** Install ROS 2 Kilted with Nav2 on Ubuntu 24.04, or use the dev container [README.md:32-37; .devcontainer/Dockerfile:50]. Set `ROS_DISTRO` first, because `setup.sh` reads it [setup.sh:4-5]. Then run `./setup.sh` for rosdep, `./build.sh` for colcon, and `source install/setup.bash` [README.md:41-44]. Set `RMW_IMPLEMENTATION=rmw_zenoh_cpp` [README.md:45; .devcontainer/devcontainer.json:30]. `build.sh` builds with `CMAKE_BUILD_TYPE=Debug` [build.sh:5-10]. Run `./test.sh` for tests [test.sh:4-5].

**Simulate.** Start the Zenoh router, then the simulation, then one exploration per robot [README.md:53-57]. The simulation defaults to world3 with two robots, `robot1` and `robot2` [src/diffrobot_decentralized/launch/multi_diffrobot_simulation.launch.py:148, 185-186]. Each exploration namespace must match a robot name. Use `robots:=` for a different team and `headless:=True use_rviz:=False` for no GUI [README.md:62-76]. The simulation does not start exploration, even though `diffrobot_simulation.launch.py` defines that include [src/diffrobot_decentralized/launch/diffrobot_simulation.launch.py:186, 209-217].

**Evaluate.** Ground truth comes from `sdf_to_gt`, and `gen_world` builds the generated worlds [src/exploration_eval/README.md:6-16, 40-62]. Check the run plan first with `run_batch <experiment> --dry-run`, then do one run [src/exploration_eval/README.md:126-131]. Each experiment file lists worlds, robot counts, seeds and methods. For example, `world3_cmp_r3` runs 20 seeds with a 1800 s timeout [src/exploration_eval/experiments/world3_cmp_r3.yaml:2-11]. Results go to `~/exploration_runs` [src/exploration_eval/exploration_eval/run_batch.py:74]. Analyse a batch with `ros2 run exploration_eval analyze <folder>`, which writes `report.md` [src/exploration_eval/README.md:162-181]. A run is invalid if its real-time factor is below 0.8 [src/exploration_eval/exploration_eval/run_batch.py:89].

## 7. Limitations and pitfalls

1. **Code defaults and YAML disagree.** The launch file loads the YAML [src/multi_diffrobot_exploration/launch/explore.launch.py:31-35]. A parameter missing from it falls back to the code default, and many values differ. Examples are `distance_weight` (2.5 in code, 1.0 in YAML), `return_to_init` (false vs true), and `blacklist_timeout_sec` (15 vs 30) [src/multi_diffrobot_exploration/src/frontier_selection.cpp:39; src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:33-34; src/multi_diffrobot_exploration/config/explore_params.yaml:59, 96-97]. Check the effective values in a run's `explore_params.yaml` [src/exploration_eval/README.md:146-147].
2. **Clocks must agree.** Rounds only line up if clocks agree. The node warns when the skew exceeds `round_guard` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:429-435; src/multi_diffrobot_exploration/include/auction_rounds.hpp:44].
3. **The namespace is required.** `namespace` defaults to empty [src/multi_diffrobot_exploration/launch/explore.launch.py:27-30]. Peers ignore empty robot IDs [src/multi_diffrobot_exploration/include/auction_rounds.hpp:145; src/multi_diffrobot_exploration/src/frontier_auction.cpp:423].
4. **Robot names must be unique in one ROS domain.** The auction, heartbeat and claim topics are absolute, so every robot on the domain hears them [src/multi_diffrobot_exploration/src/frontier_auction.cpp:134, 162; src/multi_diffrobot_exploration/src/frontier_goal_sender.cpp:78].
5. **Tie-breaks compare strings.** `robot_id` is compared as text, so `robot10` sorts before `robot2` [src/multi_diffrobot_exploration/src/frontier_auction.cpp:808; src/multi_diffrobot_exploration/include/claim_coordination.hpp:478]. This matters with ten or more robots.
6. **Real robots are not wired up.** No real-robot launch file exists. The only hardware-specific file is an RViz config, and nothing references it [src/diffrobot_decentralized/rviz/real_single_diffrobot.rviz]. `use_sim_time` is set to true in the YAML, so hardware runs need an override [src/multi_diffrobot_exploration/config/explore_params.yaml:5].
7. **Path planning is serial.** Path requests go out one after another, and a new centroid batch is skipped while one is still pending [src/multi_diffrobot_exploration/src/frontier_selection.cpp:192-196, 269, 334]. Frontiers beyond `compute_path_range` use a straight line times the correction factor [src/multi_diffrobot_exploration/src/frontier_selection.cpp:258-265].
8. **Safety valves hide behaviour.** After a few suppressions or deferrals, the robot proceeds anyway. The only trace is a warning in the log [src/multi_diffrobot_exploration/src/frontier_auction.cpp:662-664, 1068-1070].
9. **Claims depend on the local map.** A region that reaches unknown space falls back to straight-line distance [src/multi_diffrobot_exploration/include/claim_coordination.hpp:185-188].
10. **Legacy code remains.** `AuctionClock.msg` and `ExplorationMetrics.msg` are built but never used [src/diffrobot_interfaces/CMakeLists.txt:15, 18]. The `auction_clock` node is commented out [src/multi_diffrobot_exploration/CMakeLists.txt:74-75]. The metrics logger still names the topic [src/exploration_eval/exploration_eval/metrics_logger.py:51].
11. **Placeholders.** Several package descriptions and maintainers are still `TODO` [src/multi_diffrobot_exploration/package.xml:6-8; src/exploration_eval/setup.py:28-31].
12. **Debug builds can cost real-time factor.** `build.sh` builds Debug [build.sh:5]. If runs are flagged for a low real-time factor, check the build type first [src/exploration_eval/exploration_eval/run_batch.py:89].
13. **The batch runner kills every Zenoh router.** `run_batch` stops every running `rmw_zenohd`, including one you started by hand [src/exploration_eval/exploration_eval/run_batch.py:15, 91-95].
