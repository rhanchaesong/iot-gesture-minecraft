import json
import requests
import paho.mqtt.client as mqtt
from mcpi.minecraft import Minecraft

# ================= 설정 =================
CSE_IP = "10.0.20.215"      # ipconfig로 확인한 윈도우 IP
CSE_PORT = 7579
CSE_BASE = "Mobius"
CSE_ID = "Mobius2"

MQTT_HOST = "10.0.20.215"   # ipconfig로 확인한 윈도우 IP
MQTT_PORT = 1883

AE_NAME = "SRC-Test"
AE_ID = f"S{AE_NAME}"
CNT_NAME = "gesture_control"
SUB_RN = "sub_gesture"
CLIENT_ID = "gesture_mc_controller"
# ========================================

mc = Minecraft.create()
mc.postToChat("[IoT] Gesture Digital Twin Connected!")

def ensure_subscription():
    url = f"http://{CSE_IP}:{CSE_PORT}/{CSE_BASE}/{AE_NAME}/{CNT_NAME}"
    headers = {
        "Accept": "application/json",
        "X-M2M-RI": "sub_req_1",
        "X-M2M-Origin": AE_ID,
        "Content-Type": "application/vnd.onem2m-res+json; ty=23"
    }
    body = {
        "m2m:sub": {
            "rn": SUB_RN,
            "enc": {"net": [3]},
            "nu": [f"mqtt://{MQTT_HOST}:{MQTT_PORT}/{AE_ID}?ct=json"]
        }
    }
    res = requests.post(url, json=body, headers=headers)
    print(f"[SUB] status: {res.status_code}")

def control_minecraft(gesture):
    x, y, z = mc.player.getTilePos()
    print(f"[제어 실행] 제스처: {gesture} / 위치: ({x}, {y}, {z})")

    if gesture == "Open_Palm":
        mc.postToChat("[Open_Palm] Lighting ON & Flowers")
        mc.setBlocks(x + 2, y, z - 2, x + 2, y, z + 2, 89)  # 발광석 조명
        mc.setBlocks(x + 3, y, z - 2, x + 3, y, z + 2, 38)  # 꽃 생성

    elif gesture == "Closed_Fist":
        mc.postToChat("[Closed_Fist] Alert! Redstone & Lava")
        mc.setBlocks(x + 2, y, z - 2, x + 2, y, z + 2, 152) # 레드스톤 블록
        mc.setBlock(x + 3, y, z, 10)                        # 용암 경고

    elif gesture == "Victory":
        mc.postToChat("[Victory] Diamond Tower Created!")
        mc.setBlocks(x + 2, y, z - 1, x + 4, y + 2, z + 1, 57) # 3x3x3 다이아몬드 탑

    elif gesture == "Thumb_Up":
        mc.postToChat("[Thumb_Up] Confirmed! Gold Roof")
        mc.setBlocks(x + 2, y + 3, z - 2, x + 4, y + 3, z + 2, 41) # 공중 황금 블록

def on_connect(client, userdata, flags, rc):
    topic = f"/oneM2M/req/{CSE_ID}/{AE_ID}/json"
    client.subscribe(topic)
    print(f"[MQTT] Subscribed: {topic}")

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8"))
        con = data["pc"]["m2m:sgn"]["nev"]["rep"]["m2m:cin"]["con"]
        gesture = con.split(",")[0].strip()
        control_minecraft(gesture)
    except Exception:
        pass

ensure_subscription()
client = mqtt.Client(client_id=CLIENT_ID)
client.on_connect = on_connect
client.on_message = on_message
client.connect(MQTT_HOST, MQTT_PORT, 60)
client.loop_forever()
