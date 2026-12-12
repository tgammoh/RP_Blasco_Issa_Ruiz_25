cmake_minimum_required(VERSION 3.0.2)
project(robot_info)

find_package(catkin REQUIRED COMPONENTS
  robotinfo_msgs
  rospy
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS robotinfo_msgs rospy std_msgs
)

include_directories(
  ${catkin_INCLUDE_DIRS}
)

## Python nodes
catkin_install_python(PROGRAMS
  scripts/info_user_node.py
  scripts/control_node.py
  scripts/game_node.py
  scripts/result_game_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

## Launch file
install(DIRECTORY launch
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)
