# ROS Noetic - Robot Kontrol Ödevleri (Obstacle Avoidance & PID Controller)

Bu depo, Gazebo simülasyon ortamında TurtleBot3 Burger robotunun iki farklı algoritma kullanılarak gerçekleştirilen engelden kaçma ve mesafe kontrolü ödevlerini içmektedir.

## Proje İçeriği ve Ödev Tanımları

### 1. Ödev: Move-Stop-Rotate (Sonlu Durum Makinesi - FSM)
Bu senaryoda robot, kural tabanlı bir Durum Makinesi mantığıyla hareket eder:
* **MOVE:** Robot, önünde güvenli bir mesafe (0.8m) olduğu sürece sabit doğrusal hızla ilerler.
* **STOP:** LiDAR'dan gelen veri doğrultusunda kritik mesafe eşiğinin altında bir engel algılandığında doğrusal hız anında sıfırlanır.
* **ROTATE:** Robot durduktan sonra kendi ekseni etrafında dönerek önündeki engelden kurtulana kadar açısal hız uygular. Önü açıldığında tekrar `MOVE` durumuna geçer.

### 2. Ödev: PID Denetleyicisi ile Engele Yaklaşarak Yavaşlama
Bu senaryoda, robotun doğrusal hızı statik kurallar yerine dinamik bir **PID (Proportional-Integral-Derivative)** döngüsüyle yönetilir:
* Robotun anlık LiDAR verisi ile belirlenen hedef mesafe (1.0m) arasındaki fark **Hata (Error)** olarak hesaplanır.
* Robot engele yaklaştıkça hatanın azalmasıyla birlikte hızı pürüzsüz bir şekilde düşer (frenleme etkisi) ve tam hedef mesafede salınım yapmadan durur.

---

## Kurulum ve Çalıştırma Adımları

Bu paketi kendi workspace'inize dahil etmek için aşağıdaki adımları izleyin:

```bash
# Workspace'inizin src klasörüne gidin
cd ~/catkin_ws/src/

# Depoyu klonlayın
git clone [https://github.com/AhmetkKara/robot_kontrol_odevi.git](https://github.com/AhmetkKara/robot_kontrol_odevi.git)

# Workspace'i derleyin
cd ~/catkin_ws
catkin_make
source devel/setup.bash
