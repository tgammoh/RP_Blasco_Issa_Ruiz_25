# The Midnight Gospel: Clancy vs Prince Jam Roll — ROS Edition

**Robot Programming · Final Assignment, Parts I + II (ROS1 + ROS2)**
Universidad Carlos III de Madrid (UC3M) · Professor: Sofía Die-Pancorbo
Group: Blasco · Issa · Ruiz

The game from the first assignment, rebuilt as independent ROS nodes:

| Part | What it adds |
|---|---|
| **Part I** (ROS1) | 4 nodes, 3 topics and 1 custom message (publishers / subscribers) |
| **Part II** (ROS1 + ROS2) | 2 services, 1 service client, 3 parameters, 1 launcher, `ros1_bridge`, a ROS2 listener node and a rosbag recording |

---

## 1. Repository structure (`ROS` branch)

```
ROS branch
├── robotinfo_msgs/                # ROS1 – message and service package
│   ├── msg/GameUserMsg.msg        # Custom message: player data          (Part I)
│   ├── srv/GetUserScore.srv       # Service: % score of a username       (Part II)
│   ├── srv/SetGameDifficulty.srv  # Service: change the difficulty       (Part II)
│   ├── CMakeLists.txt
│   └── package.xml
├── robot_info/                    # ROS1 – Python nodes package
│   ├── scripts/
│   │   ├── info_user_node.py      # Asks for the player data + difficulty, publishes it
│   │   ├── control_node.py        # Reads the keyboard, publishes commands
│   │   ├── game_node.py           # Main game: phases, services and parameters
│   │   └── result_game_node.py    # Shows the final result, client of /user_score
│   ├── launch/robot_info.launch   # Starts the complete ROS1 game     (Part II)
│   ├── CMakeLists.txt
│   └── package.xml
├── robot_info2/                   # ROS2 (ament_python) package       (Part II)
│   ├── robot_info2/robot_info2_node.py   # Listener of /keyboard_control
│   ├── bag/robot_info2.bag/       # rosbag2 recording of /keyboard_control
│   ├── setup.py, setup.cfg, package.xml, resource/
└── README.md
```

`robotinfo_msgs` and `robot_info` go in a **catkin (ROS1) workspace**; `robot_info2` goes in a **colcon (ROS2) workspace**.

---

## 2. Requirements and dependencies

| Requirement | Version |
|---|---|
| Ubuntu | 20.04 (native or WSL2) |
| ROS1 | **Noetic** |
| ROS2 | **Foxy** |
| Python | 3.8 (included with Ubuntu 20.04) |
| Pygame | 2.x |
| xterm | used by the launcher to open the interactive nodes |
| ros1_bridge | binary package `ros-foxy-ros1-bridge` |

Install ROS Noetic (<https://wiki.ros.org/noetic/Installation/Ubuntu>) and ROS2 Foxy (<https://docs.ros.org/en/foxy/Installation/Ubuntu-Install-Debians.html>), then the rest:

```bash
sudo apt update
sudo apt install -y python3-pip xterm ros-foxy-ros1-bridge python3-colcon-common-extensions
pip3 install pygame
```

> **Do not source ROS1 and ROS2 automatically in `~/.bashrc`.** Each terminal below says which one to load. Only the bridge terminal loads both.
>
> **WSL users:** the game window and the xterm windows need WSLg (included in Windows 11). Sound may not work under WSL; the game detects this and keeps running without audio.

---

## 3. Build

```bash
# 1. Clone the ROS branch once
git clone -b ROS https://github.com/RP-Blasco-Issa-Ruiz-25/RP_Blasco_Issa_Ruiz_25.git ~/RP_Blasco_Issa_Ruiz_25

# 2. ROS1 workspace (catkin)
mkdir -p ~/game_ws/src
ln -s ~/RP_Blasco_Issa_Ruiz_25/robotinfo_msgs ~/game_ws/src/
ln -s ~/RP_Blasco_Issa_Ruiz_25/robot_info     ~/game_ws/src/
source /opt/ros/noetic/setup.bash
cd ~/game_ws && catkin_make

# 3. ROS2 workspace (colcon) - in a NEW terminal
mkdir -p ~/game_ros2_ws/src
ln -s ~/RP_Blasco_Issa_Ruiz_25/robot_info2 ~/game_ros2_ws/src/
source /opt/ros/foxy/setup.bash
cd ~/game_ros2_ws && colcon build --symlink-install
```

Symbolic links keep a single copy of the code: editing the repository updates both workspaces. Check that ROS1 knows the message and the services:

```bash
source /opt/ros/noetic/setup.bash && source ~/game_ws/devel/setup.bash
rosmsg show robotinfo_msgs/GameUserMsg
rossrv show robotinfo_msgs/GetUserScore
rossrv show robotinfo_msgs/SetGameDifficulty
```

---

## 4. Run the ROS1 game

### Option A — launcher (Part II, recommended)

```bash
source /opt/ros/noetic/setup.bash && source ~/game_ws/devel/setup.bash
roslaunch robot_info robot_info.launch                  # purple player (default)
roslaunch robot_info robot_info.launch player_color:=1  # 1 red, 2 purple, 3 blue
```

The launcher starts `roscore` (if needed) and the 4 nodes:

- `game_node` and `result_game_node` write their logs in the launch terminal.
- `info_user_node` opens an **xterm window**: type the full name, username, age and difficulty there.
- `control_node` opens another **xterm window**: **keep it selected and play from there**.
- Closing the game window stops the whole launch (`required="true"`).

### Option B — one terminal per node (Part I style)

Load ROS1 in each terminal (`source /opt/ros/noetic/setup.bash && source ~/game_ws/devel/setup.bash`) and start, in this order:

| # | Command | What to do |
|---|---|---|
| 1 | `roscore` | ROS master — always first |
| 2 | `rosrun robot_info result_game_node.py` | Shows the final result at the end |
| 3 | `rosrun robot_info game_node.py` | The game window opens on the welcome screen |
| 4 | `rosrun robot_info info_user_node.py` | Type your full name, username, age and difficulty |
| 5 | `rosrun robot_info control_node.py` | **Keep this terminal selected and play from here** |

### Controls (typed in the `control_node` terminal)

| Key | Command sent | Effect in the game |
|---|---|---|
| ↑ ↓ ← → | `UP` `DOWN` `LEFT` `RIGHT` | Move Clancy |
| Space | `SHOOT` | Fire heart arrows |
| Enter | `START` | Start the game from the welcome screen |
| R | `RESTART` | Play again from the end screen |
| Q / Esc | `QUIT` | End the game (during play) or close it (welcome / end screen) |
| Ctrl+C | — | Stop the node |

### Gameplay

Dodge **Prince Jam Roll** and the **cosmic asteroids**, shoot them with heart arrows and collect **multiverse shoes**. You have 3 lives.

| Action | Points |
|---|---|
| Defeat Prince Jam Roll | +100 |
| Destroy an asteroid | +50 |
| Collect a pair of shoes | +50 |
| Dodge an enemy or asteroid | +10 |

The level rises every 400 points and enemies get faster. The chosen difficulty sets the starting speed: **easy ×0.7**, **medium ×1.0**, **hard ×1.4**. Every 20 levels Clancy warps through the Multiverse Simulator into a deeper space sector.

---

## 5. Services, parameters and launcher (Part II)

### Services — offered by `game_node`

| Service | Type | Request → Response | Behaviour |
|---|---|---|---|
| `/user_score` | `robotinfo_msgs/GetUserScore` | `string username` → `int64 score` | Returns the score of that user as a **percentage of 2000 points** (capped at 100 %). Uses the user's last finished game, or the current score if the game is still running. Unknown user → `-1`. |
| `/difficulty` | `robotinfo_msgs/SetGameDifficulty` | `string change_difficulty` → `bool success` | Accepts `easy`, `medium` or `hard`. Returns `True` and changes the difficulty **only in phase1** (welcome screen); otherwise returns `False`. |

**Clients:**
- `result_game_node` calls `/user_score` with the username when the game ends and prints the percentage.
- `info_user_node` calls `/difficulty` with the level chosen by the player, before publishing the player data (so the game is still in phase1).

They can also be called by hand:

```bash
rosservice call /difficulty "change_difficulty: 'hard'"   # True in phase1, False otherwise
rosservice call /user_score "username: 'player01'"
```

### Parameters — created in `game_node` (private: `/game_node/<name>`)

| Parameter | Type | Function |
|---|---|---|
| `/game_node/user_name` | string | Name of the player, set when `/user_information` arrives |
| `/game_node/change_player_color` | int | Player colour: **1 red, 2 purple, 3 blue**. Read every 0.5 s, so it can be changed during the game |
| `/game_node/screen_param` | string | Current phase: `phase1` (welcome), `phase2` (game), `phase3` (final) |

```bash
rosparam get /game_node                         # all three parameters
rosparam set /game_node/change_player_color 3   # Clancy turns blue
rosparam get /game_node/screen_param            # phase1 / phase2 / phase3
```

### Launcher — `robot_info/launch/robot_info.launch`

Starts `game_node`, `result_game_node`, `info_user_node` and `control_node`. Argument `player_color` (default `2`) sets the `change_player_color` parameter.

---

## 6. ROS1 → ROS2 bridge, listener and rosbag (Part II)

`ros1_bridge` (binary install) forwards the `std_msgs/String` commands that `control_node` publishes on `/keyboard_control` to ROS2, where `robot_info2_node` listens to them.

Start the ROS1 game first (section 4), then open these terminals:

| # | Terminal | Commands |
|---|---|---|
| 1 | **Bridge** (ROS1 + ROS2) | `source /opt/ros/noetic/setup.bash`<br>`source /opt/ros/foxy/setup.bash`<br>`export ROS_MASTER_URI=http://localhost:11311`<br>`ros2 run ros1_bridge dynamic_bridge` |
| 2 | **ROS2 listener** | `source /opt/ros/foxy/setup.bash && source ~/game_ros2_ws/install/setup.bash`<br>`ros2 run robot_info2 robot_info2_node` |
| 3 | **rosbag (ROS2)** | `source /opt/ros/foxy/setup.bash`<br>`cd ~/RP_Blasco_Issa_Ruiz_25/robot_info2/bag`<br>`ros2 bag record -o robot_info2.bag /keyboard_control` |

Play the game: each key pressed in `control_node` appears in the listener terminal (`Command #N received from ROS1: UP`). The bridge only creates the link when there is a ROS1 publisher and a ROS2 subscriber (the listener or `ros2 bag record`). Stop the recording with Ctrl+C.

Check and replay the recording:

```bash
ros2 bag info robot_info2.bag
ros2 bag play robot_info2.bag      # the listener prints the recorded commands again
```

> In ROS2 Foxy, `-o robot_info2.bag` creates a folder named `robot_info2.bag/` with `metadata.yaml` and the `.db3` file.

---

## 7. Node-to-node communication

```
ROS1                                                                     game_node params:
                                                                           user_name
 info_user_node ──── /user_information (GameUserMsg) ───► game_node        change_player_color
                                                     └──► result_game_node screen_param
 info_user_node ════ srv /difficulty (SetGameDifficulty) ═══► game_node

 control_node ────── /keyboard_control (String) ────────► game_node
                                                     └──► ros1_bridge ──► ROS2: robot_info2_node
                                                                                ros2 bag record
 game_node ───────── /result_information (Int64) ───────► result_game_node

 result_game_node ══ srv /user_score (GetUserScore) ════► game_node

 ───► topic (publisher → subscriber)      ═══► service call (client → server)
```

### Topics

| Topic | Message type | Publisher | Subscribers |
|---|---|---|---|
| `/user_information` | `robotinfo_msgs/GameUserMsg` | `info_user_node` | `game_node`, `result_game_node` |
| `/keyboard_control` | `std_msgs/String` | `control_node` | `game_node`, `robot_info2_node` (ROS2, via bridge) |
| `/result_information` | `std_msgs/Int64` | `game_node` | `result_game_node` |

### Services

| Service | Type | Server | Client |
|---|---|---|---|
| `/user_score` | `robotinfo_msgs/GetUserScore` | `game_node` | `result_game_node` |
| `/difficulty` | `robotinfo_msgs/SetGameDifficulty` | `game_node` | `info_user_node` (or `rosservice call`) |

### Custom message and services

```
# GameUserMsg.msg          # GetUserScore.srv        # SetGameDifficulty.srv
string name                string username           string change_difficulty
string username            ---                       ---
int64 age                  int64 score               bool success
```

### Nodes

**`info_user_node`** (`info_user_node.py`)
Asks for the full name, username, age and difficulty in the terminal and validates them (letters only for the name, 3–20 letters/numbers/`_` for the username, age 1–120, difficulty easy/medium/hard). It sends the difficulty to `/difficulty` and then publishes the player data once on `/user_information`. The publisher is *latched*, so nodes that start later still receive the data.

**`control_node`** (`control_node.py`)
Only handles keyboard input. It reads keys directly from its terminal (no Enter needed) and publishes one capital-letter command per key press on `/keyboard_control`.

**`game_node`** (`game_node.py`) — main node, split into three phase methods:
1. `welcome_phase()` (`phase1`) — receives the player data, stores it in the class and greets the player by name. The difficulty can only be changed here. Waits for `START`.
2. `game_phase()` (`phase2`) — runs the game and moves Clancy according to the commands received from `control_node`.
3. `final_phase()` (`phase3`) — detects the end of the game, calculates the final score and publishes it on `/result_information`. Offers `RESTART` or `QUIT`.

It also offers the `/user_score` and `/difficulty` services and keeps the three parameters up to date. It logs every phase change: `"Welcome phase started."`, `"Game phase started."`, `"Final phase reached, calculating score."`

**`result_game_node`** (`result_game_node.py`)
Subscribes to `/user_information` and `/result_information`. When it has both, it calls `/user_score` and prints the username, the score and the percentage. The two messages can arrive in any order.

**`robot_info2_node`** (ROS2, `robot_info2/robot_info2_node.py`)
Subscribes to `/keyboard_control` (received from ROS1 through `ros1_bridge`) and logs every command.

### Useful commands to inspect the system

```bash
rosnode list                         # the 4 ROS1 nodes
rostopic list                        # the 3 topics
rosservice list                      # includes /user_score and /difficulty
rosparam get /game_node              # the 3 parameters
rostopic echo /keyboard_control      # watch the commands live
rqt_graph                            # draw the node/topic graph
ros2 topic list                      # (ROS2) /keyboard_control appears once bridged
ros2 topic echo /keyboard_control    # (ROS2) watch the bridged commands
```

---

## 8. Design notes

- **Every node is a class in its own file**, and nothing uses global variables: publishers, subscribers, services, player data, score and state all live inside each class.
- **Thread safety:** ROS callbacks and services run in separate threads from the Pygame loop. `game_node` puts incoming commands in a thread-safe queue, and a lock makes the phase1 check of `/difficulty` and the change to phase2 atomic.
- **Smooth movement from discrete commands:** each movement command keeps Clancy moving for a few frames. Holding an arrow key makes the terminal repeat the command, so the movement continues while the key is held.
- **Parameters:** private to `game_node` (`~name`), so they appear as `/game_node/user_name`, etc. `change_player_color` is re-read twice per second instead of every frame to avoid flooding the ROS master.
- **Logging:** every node uses `rospy.loginfo` / `get_logger().info` to report what it is doing.
