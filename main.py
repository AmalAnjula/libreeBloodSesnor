import requests
import time
from datetime import datetime
# Step 1: Define API Endpoints
import paho.mqtt.client as mqtt

# MQTT Broker Settings
BROKER = "broker.emqx.io"  # Use your broker's address
PORT = 1883  # Default MQTT port
TOPIC = "urTopic"  # Change to your desired topic

# Connect to the broker

LOGIN_URL = "https://api-eu2.libreview.io/llu/auth/login"  # Replace with actual login URL
GLUCOSE_READINGS_URL = "https://api-eu2.libreview.io/llu/connections"  # Replace with actual readings API URL

# Step 2: User Credentials (Replace with your actual credentials)
email = "xxx@gmail.com"
password = "urPassword"  # NEVER hardcode passwords; use environment variables instead

oldVal="none"
def wrtLog():
        with open("mylog.log", "a") as f:
                f.write(f"---- {datetime.now()} ----\n")
# Step 3: Login to get auth_token
def login():

    headers = {
        "accept-encoding": "gzip",
        "cache-control": "no-cache",
        "connection": "Keep-Alive",
        "content-type": "application/json",
        "product": "llu.android",
        "version": "4.7.1"
    }
	
	 payload = {"email": email, "password": password}
    print(payload)
    response = requests.post(LOGIN_URL, json=payload, headers=headers)

    if response.status_code == 200:
        data = response.json()
        #print(response.text)
        auth_token = data["data"]["authTicket"]["token"]
        print("Login successful. Token retrieved.")

        return auth_token
    else:

        return None


# Step 4: Get Glucose Readings
def get_glucose_readings(auth_token):
    global oldVal
    print("read data********")
    headers = {
        "accept-encoding": "gzip",
        "cache-control": "no-cache",
        "connection": "Keep-Alive",
        "content-type": "application/json",
        "product": "llu.android",
        "version": "4.7.1",
        "Authorization": f"Bearer {auth_token}"
    }

    response = requests.get(GLUCOSE_READINGS_URL, headers=headers)

    if response.status_code == 200:
        json_data = response.json()
        #print("Glucose Readings:", readings)

        glucose_level = json_data["data"][0]["glucoseMeasurement"][
		            "ValueInMgPerDl"]
        trend_arrow = json_data["data"][0]["glucoseMeasurement"]["TrendArrow"]
        is_high = json_data["data"][0]["glucoseMeasurement"]["isHigh"]
        is_low = json_data["data"][0]["glucoseMeasurement"]["isLow"]
        high_alarm = json_data["data"][0]["alarmRules"]["h"]["th"]
        low_alarm = json_data["data"][0]["alarmRules"]["l"]["th"]
        timestamp = json_data["data"][0]["glucoseMeasurement"]["Timestamp"]
        if oldVal==timestamp:
         timestamp="* No sensor"
        oldVal=timestamp
        # Printing the extracted information
        print(f"Glucose Level: {glucose_level} mg/dL")
        print(f"Trend Arrow: {trend_arrow}")
        print(f"Is High?: {is_high}")
        print(f"Is Low?: {is_low}")
        print(f"High Alarm: {high_alarm} mg/dL")
        print(f"Low Alarm: {low_alarm} mg/dL")
        print(f"Time: {timestamp}")
        # Create a payload to send
        mqttpayload = {
            "time": timestamp,
            "glucose_level": glucose_level,
            "trend_arrow": trend_arrow,
            "is_high": is_high,
            "is_low": is_low,
            "high_alarm": high_alarm,
            "low_alarm": low_alarm
        }
        return mqttpayload
    else:
        print("Failed to fetch readings:", response.json())
        return None


# MQTT Callbacks
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT Broker with result code:", rc)
    client.subscribe("amalLibSfamSer")


def on_message(client, userdata, msg):
    print(
        f"MQTT Message Received: {msg.payload.decode()} on topic {msg.topic}")


# Initialize MQTT Client
mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

# Connect to MQTT broker
mqtt_client.connect(BROKER, PORT, 60)
mqtt_client.loop_start()  # Start MQTT loop in the background

# Step 5: Run the Script
if __name__ == "__main__":
    count=0
    epaper_count=0
    while (True):
        count=count+1
        print("count",count)
        time.sleep(1)
        if count <60:
            continue
        try:
            token = login()
            if token:
                tt = get_glucose_readings(token)
                print(tt)
                epaper_count=epaper_count+1
                if epaper_count==3:
                   epaper_count=0
                   mqtt_client.publish(TOPIC, str(tt))
				                      print("epaper sent**********")
                time.sleep(0.5)
                mqtt_client.publish("mqttTpoic",str(tt))
                print("Published glucose data to MQTT oled.")
                count=0
                wrtLog()
        except:
            pass