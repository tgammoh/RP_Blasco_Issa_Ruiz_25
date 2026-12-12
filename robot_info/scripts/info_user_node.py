#!/usr/bin/env python3
""" INFO_USER_NODE
Asks the player for their full name, username, and age in the terminal,
validates them and publishes them on /user_information (GameUserMsg).

Part II: it also asks for the difficulty (easy / medium / hard) and sends it to
game_node through the /difficulty service (SetGameDifficulty). This is done
BEFORE publishing the player data, so the game is still in phase1.
"""

import re
import rospy
from robotinfo_msgs.msg import GameUserMsg
from robotinfo_msgs.srv import SetGameDifficulty


class InfoUserNode:

    def __init__(self):
        
        rospy.init_node('info_user_node')

        # we set latch = True --> ROS keeps the last message and also delivers it to nodes that start (subscribe) after we published it.
        self.user_pub = rospy.Publisher('/user_information', GameUserMsg, queue_size=1, latch=True)


        # Part II: client of the /difficulty service offered by game_node
        self.difficulty_client = rospy.ServiceProxy('/difficulty', SetGameDifficulty)

        self.name = ""
        self.username = ""
        self.age = 0
        self.difficulty = "medium"

        rospy.loginfo("info_user_node started. Asking for player information...")

    
    def ask_name(self):

        while not rospy.is_shutdown():
            name = input("Enter your full name: ").strip()
            words = name.split()
            if len(words) >= 1 and all (w.replace("-", "").replace("'", "").isalpha() for w in words):
                return " ".join(words)

            print(" Invalid name. Use letters only, with optional hyphens or spaces.")

    def ask_username(self):
        
        while not rospy.is_shutdown():

            username = input("Enter your username: ").strip()
            if re.fullmatch(r"\w{3,20}", username):
                return username
            print(" Invalid username, use 3-20 letters, numbers or _ (no spaces).")

    def ask_age(self):

        while not rospy.is_shutdown():
            
            text = input("Enter your age: ").strip()
            if text.isdigit() and 1 <= int(text) <= 120:
                return int(text)
            print(" Invalid age, use a number between 1 and 120.")

    def ask_difficulty(self):

        options = {"1": "easy", "2": "medium", "3": "hard"}
        while not rospy.is_shutdown():
            text = input("Choose difficulty [1] easy  [2] medium  [3] hard (Enter = medium): ").strip().lower()
            if text == "":
                return "medium"
            if text in options:
                return options[text]
            if text in options.values():
                return text
            print(" Invalid difficulty, type 1, 2, 3, easy, medium or hard.")

    def send_difficulty(self):
        """Calls /difficulty. game_node only accepts it while it is in phase1."""
        try:
            rospy.loginfo("Waiting for the /difficulty service...")
            self.difficulty_client.wait_for_service(timeout=10.0)
            response = self.difficulty_client(self.difficulty)
        except rospy.ROSException:
            rospy.logwarn("/difficulty is not available (is game_node running?). Keeping the default.")
            return
        except rospy.ServiceException as error:
            rospy.logwarn("/difficulty call failed: %s", error)
            return

        if response.success:
            rospy.loginfo("Difficulty set to %s", self.difficulty.upper())
        else:
            rospy.logwarn("game_node refused the difficulty change (the game is not in phase1)")


    def collect_user_info(self):
        self.name = self.ask_name()
        self.username = self.ask_username()
        self.age = self.ask_age()
        self.difficulty = self.ask_difficulty()

        rospy.loginfo(" Player information validated: %s (%s), %d years old, difficulty %s",
                      self.name, self.username, self.age, self.difficulty)


    def publish_user_info(self):
        msg = GameUserMsg()
        msg.name = self.name 
        msg.username = self.username 
        msg.age = self.age 
        self.user_pub.publish(msg)
        rospy.loginfo("Player information published on /user_information")

    def run(self):
        self.collect_user_info()
        # The difficulty goes first: game_node can only start (leave phase1)
        # after it has received the player information.
        self.send_difficulty()
        self.publish_user_info()
        rospy.loginfo("Done, keeping node alive so late subscribers get the data.")
        rospy.spin()

if __name__ == '__main__':

    try:
        node = InfoUserNode()
        node.run()
    except (rospy.ROSInterruptException, KeyboardInterrupt, EOFError):
        pass
        



