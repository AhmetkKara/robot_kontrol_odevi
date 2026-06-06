#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

class MoveStopRotate:
    def __init__(self):
        rospy.init_node('move_stop_rotate_node', anonymous=True)
        
        # Publisher ve Subscriber tanımlamaları
        self.cmd_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)
        self.laser_sub = rospy.Subscriber('/scan', LaserScan, self.laser_callback)
        
        self.move_cmd = Twist()
        self.state = "MOVE" # Başlangıç durumu
        self.safe_distance = 0.8 # Güvenli mesafe (metre)
        
        rospy.loginfo("Move-Stop-Rotate Düğümü Başlatıldı...")

    def laser_callback(self, msg):
        # Lazer taramasının tam önündeki (0. derece) veriyi alıyoruz
        # Genelde msg.ranges listesinin ortası veya başı robotun tam önüdür.
        # TurtleBot için 0. indeks tam önüdür. Sağ ve sol açıları da hesaba katmak için küçük bir dilim alıyoruz:
        front_ranges = msg.ranges[0:15] + msg.ranges[345:360]
        
        # Sonsuz (inf) veya geçersiz değerleri temizleyip en yakın mesafeyi buluyoruz
        clean_ranges = [r for r in front_ranges if msg.range_min < r < msg.range_max]
        
        if not clean_ranges:
            return
            
        min_distance = min(clean_ranges)

        # DURUM MAKİNESİ (State Machine) MANTIĞI
        if self.state == "MOVE":
            if min_distance < self.safe_distance:
                self.state = "STOP"
            else:
                self.move_cmd.linear.x = 0.2  # Düz git
                self.move_cmd.angular.z = 0.0
                
        elif self.state == "STOP":
            rospy.loginfo("Engel tespit edildi! Duruluyor...")
            self.move_cmd.linear.x = 0.0
            self.move_cmd.angular.z = 0.0
            self.cmd_pub.publish(self.move_cmd)
            rospy.sleep(0.5) # Yarım saniye tam durma beklemesi
            self.state = "ROTATE"
            
        elif self.state == "ROTATE":
            if min_distance > (self.safe_distance + 0.3): # Önü tamamen açılana kadar dön
                self.state = "MOVE"
            else:
                rospy.loginfo("Dönülüyor...")
                self.move_cmd.linear.x = 0.0
                self.move_cmd.angular.z = 0.5 # Kendi ekseninde dönme hızı

        # Hız komutunu robota gönder
        self.cmd_pub.publish(self.move_cmd)

if __name__ == '__main__':
    try:
        robot = MoveStopRotate()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
