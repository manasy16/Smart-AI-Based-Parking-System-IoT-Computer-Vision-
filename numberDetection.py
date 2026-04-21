import cv2
import easyocr
import re
import numpy as np
from collections import Counter
import requests
import time   
import json 

ESP_IP = "http://10.150.247.215/assign"

# ================= INIT =================
reader = easyocr.Reader(['en'])

slots = {
    "S1": None,
    "S2": None,
    "S3": None,
  
  
  
  
  
  
  
  
   "EV1": None,
    "EV2": None
}

#  track vehicle time
vehicle_time = {}

# ===== DASHBOARD EXPORT =====
def write_dashboard_data():
    data = {
        "slots": slots,
        "vehicle_time": {
            k: time.strftime('%I:%M:%S %p', time.localtime(v))
            for k, v in vehicle_time.items()
        }
    }
    with open("data.json", "w") as f:
        json.dump(data, f) 
# ============================

plate_history = []
last_sent_plate = None

# ================= FUNCTIONS =================

def clean_plate(text):
    text = re.sub(r'[^A-Z0-9]', '', text.upper())
    pattern = r'[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{3,4}'
    return re.findall(pattern, text)

def is_valid_plate(plate):
    return plate is not None and len(plate) >= 8

def detect_ev(plate_img):
    hsv = cv2.cvtColor(plate_img, cv2.COLOR_BGR2HSV)

    lower_green = np.array([35, 50, 50])
    upper_green = np.array([85, 255, 255])

    mask = cv2.inRange(hsv, lower_green, upper_green)
    green_ratio = cv2.countNonZero(mask) / (plate_img.size / 3)

    return "EV" if green_ratio > 0.15 else "NORMAL"

# ================= UPDATED SLOT LOGIC =================

def assign_slot(vehicle_type, plate):

    current_time = time.time()

    # ===== IF VEHICLE ALREADY EXISTS =====
    if plate in slots.values():

        last_time = vehicle_time.get(plate, 0)

        #  EXIT CONDITION
        if current_time - last_time > 10:

            # free slot
            for s in slots:
                if slots[s] == plate:
                    slots[s] = None
                    break

            vehicle_time.pop(plate, None)

            return "EXIT"

        else:
            return None  # ignore fast duplicate

    # ===== NEW ENTRY =====
    if vehicle_type == "EV":
        for s in ["EV1", "EV2"]:
            if slots[s] is None:
                slots[s] = plate
                vehicle_time[plate] = current_time
                return s

    else:
        for s in ["S1", "S2", "S3"]:
            if slots[s] is None:
                slots[s] = plate
                vehicle_time[plate] = current_time
                return s

    return "FULL"

# ================= CAMERA =================

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.resize(frame, (1280, 720))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    edges = cv2.Canny(gray, 100, 200)
    contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        aspect_ratio = w / float(h)

        if 2 < aspect_ratio < 6 and w > 100 and h > 30:

            plate_region = frame[y:y+h, x:x+w]
            gray_plate = cv2.cvtColor(plate_region, cv2.COLOR_BGR2GRAY)

            ocr_results = reader.readtext(gray_plate)

            texts = []
            for (_, text, prob) in ocr_results:
                if prob > 0.3:
                    cleaned = re.sub(r'[^A-Z0-9]', '', text.upper())
                    texts.append(cleaned)

            combined = "".join(texts)
            plates = clean_plate(combined)

            if plates:
                plate = plates[0]
                print("Detected:", plate)

                plate_history.append((plate, plate_region))

                cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
                cv2.putText(frame, plate, (x,y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,0), 2)

    # ================= FINAL DECISION =================
    if len(plate_history) >= 6:

        plates_only = [p[0] for p in plate_history]
        final_plate = Counter(plates_only).most_common(1)[0][0]

        if not is_valid_plate(final_plate):
            print("Invalid plate skipped:", final_plate)
            plate_history.clear()
            continue

        plate_img = plate_history[-1][1]

        vehicle_type = detect_ev(plate_img)
        slot = assign_slot(vehicle_type, final_plate)

        write_dashboard_data() 

        print("\n===== FINAL RESULT =====")
        print(f"Plate: {final_plate}")
        print(f"Type: {vehicle_type}")
        print(f"Slot: {slot}")
        print("========================\n")

        #  SEND ONLY IF VALID
        if slot is not None and final_plate != last_sent_plate:
            try:
                print("Sending to ESP32...")
                print("DEBUG:", final_plate, slot, vehicle_type)

                requests.get(ESP_IP, params={
                    "plate": final_plate,
                    "slot": slot if slot != "EXIT" else "EXIT",
                    "type": vehicle_type
                }, timeout=2)

                print("Sent successfully ✅")
                last_sent_plate = final_plate

            except Exception as e:
                print("ESP32 not reachable ❌", e)

        plate_history.clear()

    cv2.imshow("Smart Parking Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()