#!/usr/bin/env python3
"""
RESULT_GAME_NODE
Subscribes to /user_information (GameUserMsg) and /result_information (std_msgs/Int64)
and shows a final message with username and score.

Part II: it is also a CLIENT of the /user_score service (GetUserScore). Once the
game has finished, it sends the username to game_node and prints the
percentage score it receives.
"""

import rospy
from std_msgs.msg import Int64
from robotinfo_msgs.msg import GameUserMsg
from robotinfo_msgs.srv import GetUserScore


class ResultGameNode:

    SERVICE_TIMEOUT = 5.0   # seconds to wait for /user_score

    def __init__(self):

        rospy.init_node('result_game_node')

        self.username = None
        self.age = None
        self.final_score = None

        rospy.Subscriber('/user_information', GameUserMsg, self.user_callback)
        rospy.Subscriber('/result_information', Int64, self.score_callback)

        # Part II: client of the /user_score service offered by game_node
        self.user_score_client = rospy.ServiceProxy('/user_score', GetUserScore)

        rospy.loginfo("result_game_node started. Waiting for player info and final score...")

    def user_callback(self, msg):
        self.username = msg.username
        self.age = msg.age
        rospy.loginfo("Player information received: username=%s, age=%d", self.username, self.age)
        self.show_result()

    def score_callback(self, msg):
        self.final_score = msg.data
        rospy.loginfo("Final score received: %d", self.final_score)
        self.show_result()

    def request_score_percentage(self):
        """Calls /user_score with the username. Returns the %, or None on error."""
        try:
            rospy.loginfo("Calling /user_score for '%s'...", self.username)
            self.user_score_client.wait_for_service(timeout=self.SERVICE_TIMEOUT)
            response = self.user_score_client(self.username)
        except rospy.ROSException:
            rospy.logwarn("/user_score is not available (is game_node running?)")
            return None
        except rospy.ServiceException as error:
            rospy.logwarn("/user_score call failed: %s", error)
            return None

        if response.score < 0:
            rospy.logwarn("/user_score does not know the user '%s'", self.username)
            return None
        rospy.loginfo("/user_score answered: %d %%", response.score)
        return response.score

    def show_result(self):
        # Messages can arrive in any order: wait until we have both
        if self.username is None or self.final_score is None:
            return

        percentage = self.request_score_percentage()

        print("")
        print("=" * 40)
        print("          GAME OVER")
        print(" Player : %s " % self.username)
        print(" Score  : %d " % self.final_score)
        if percentage is not None:
            print(" Score %%: %d %% (from /user_score)" % percentage)
        else:
            print(" Score %: not available")
        print("=" * 40)
        rospy.loginfo("Final result displayed for %s", self.username)

    def run(self):
        rospy.spin()


if __name__ == '__main__':

    try:
        node = ResultGameNode()
        node.run()

    except rospy.ROSInterruptException:
        pass
