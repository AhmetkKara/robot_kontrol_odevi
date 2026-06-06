#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

class ObstaclePID:
    def __init__(self):
        rospy.init_node('obstacle_pid_node', anonymous=True)
        
        self.cmd_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)
        self.laser_sub = rospy.Subscriber('/scan', LaserScan, self.laser_callback)
        
        self.move_cmd = Twist()
        
        # PID Parametreleri (Gazebo'daki robota göre bu değerleri ince ayar (tuning) yapabilirsin)
        self.Kp = 0.6
        self.Ki = 0.001
        self.Kd = 0.3
        
        self.target_distance = 1.0  # Robotun engele tam 1 metre kala durmasını istiyoruz
        
        # PID için geçmiş veriler
        self.last_error = 0.0
        self.integral = 0.0
        self.last_time = rospy.get_time()

        rospy.loginfo("PID Engel Kontrol Düğümü Başlatıldı...")

    def laser_callback(self, msg):
        current_time = rospy.get_time()
        dt = current_time - self.last_time
        if dt <= 0:
            return

        # Robotun tam önündeki mesafeyi alıyoruz
        front_ranges = msg.ranges[0:10] + msg.ranges[350:360]
        clean_ranges = [r for r in front_ranges if msg.range_min < r < msg.range_max]
        
        if not clean_ranges:
            return
            
        current_distance = min(clean_ranges)

        # HATA HESAPLAMA (Mevcut konumun hedeften ne kadar uzakta?)
        # Örn: Engel 3m uzaktaysa, hata = 3 - 1 = 2 (Pozitif -> İleri git)
        # Örn: Engel 1m uzaktaysa, hata = 1 - 1 = 0 (Sıfır -> Dur)
        error = current_distance - self.target_distance

        # PID Terimlerinin Hesaplanması
        p_term = self.Kp * error
        self.integral += error * dt
        i_term = self.Ki * self.integral
        derivative = (error - self.last_error) / dt
        d_term = self.Kd * derivative

        # Toplam Kontrol Çıkışı (Doğrusal Hız)
        linear_speed = p_term + i_term + d_term

        # Robotun geriye çılgınca gitmesini önlemek ve maksimum hızı sınırlamak için (Satürasyon)
        max_speed = 0.3
        if linear_speed > max_speed:
            linear_speed = max_speed
        elif linear_speed < 0: # Engele çok girerse geri kaçmasın, dursun istiyorsan 0'a eşitle
            linear_speed = 0.0

        # Komutları ata
        self.move_cmd.linear.x = linear_speed
        self.move_cmd.angular.z = 0.0  # Bu senaryoda sadece düz hat kontrolü yapıyoruz
        
        self.cmd_pub.publish(self.move_cmd)

        # Geçmiş değerleri güncelle
        self.last_error = error
        self.last_time = current_time
        
        rospy.loginfo(f"Mesafe: {current_distance:.2f}m | Hata: {error:.2f} | Hız: {linear_speed:.2f}")

if __name__ == '__main__':
    try:
        robot = ObstaclePID()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
