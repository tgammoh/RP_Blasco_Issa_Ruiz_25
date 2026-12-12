cmake_minimum_required(VERSION 3.0.2)
project(robotinfo_msgs)

find_package(catkin REQUIRED COMPONENTS
  message_generation
  std_msgs
)

## Custom message: player data (Part I)
add_message_files(
  FILES
  GameUserMsg.msg
)

## Services offered by game_node (Part II)
add_service_files(
  FILES
  GetUserScore.srv
  SetGameDifficulty.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS message_runtime std_msgs
)

include_directories(
  ${catkin_INCLUDE_DIRS}
)
