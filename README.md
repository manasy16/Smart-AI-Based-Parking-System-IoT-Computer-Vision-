# 🚗 Smart AI-Based Parking System (IoT + Computer Vision)

A real-time intelligent parking system that uses **AI-powered number plate detection + IoT automation** to manage parking efficiently.

---

## 🔥 Features

- 🎥 Real-time number plate detection using OpenCV + EasyOCR
- 🚪 Automatic gate control using ESP32 + Servo Motor
- 🅿️ Smart slot allocation (Normal + EV support)
- 📟 LCD display for user interaction
- 📡 Ultrasonic-based entry & exit detection (direction-aware)
- 🔁 Real-time parking status updates
- 🧠 Sequence-based movement detection (Entry vs Exit)

---

## 🧠 System Architecture

---

## ⚙️ Tech Stack

### 🧠 AI / Software
- Python
- OpenCV
- EasyOCR
- Requests (HTTP communication)

### 🔌 Hardware / IoT
- ESP32 (NodeMCU)
- Ultrasonic Sensors (HC-SR04)
- IR Sensors (Slot Detection)
- Servo Motor (Gate Control)
- 16x2 LCD Display

---

## 🏗️ Hardware Setup

### 📌 Components Used

| Component | Purpose |
|----------|--------|
| ESP32 | Main controller |
| Ultrasonic Sensors | Entry & Exit detection |
| IR Sensors | Slot occupancy |
| Servo Motor | Gate opening |
| LCD 16x2 | Display messages |

---

## 🔁 Working Flow

1. Car arrives at entry
2. Laptop camera scans number plate
3. AI processes plate → assigns slot
4. Python sends data to ESP32
5. ESP32 opens gate
6. Car parks → IR sensor confirms occupancy
7. Exit sequence detected → slot freed
8. LCD displays system status

---

## 📊 Flow Diagram
<img width="820" height="3067" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/0d6b091d-117e-4111-b258-458268c02df0" />


<img width="1919" height="1025" alt="Screenshot 2026-04-21 202128" src="https://github.com/user-attachments/assets/69e2f247-df99-4c07-9ba1-d5a7a612c0f1" />

<img width="561" height="1280" alt="WhatsApp Image 2026-04-15 at 1 28 39 AM" src="https://github.com/user-attachments/assets/0469b6c4-2a95-4765-9aba-2c2f4ea5d62f" />
