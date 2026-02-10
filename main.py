#.venv_SNTH
import paho.mqtt.client as mqtt
import json
import telebot
import threading
import os
from dotenv import load_dotenv

load_dotenv()


# Topics from mqtt (zigbee dongle topics)
TOPICS = ["zigbee2mqtt/Door_Lukas", "zigbee2mqtt/Window_Lukas"]

MQTT_BROKER = os.getenv("MQTT_BROKER")
BOT_TOKEN = os.getenv("TG_TOKEN")
CHAT_ID = os.getenv("TG_CHAT_ID")
bot = telebot.TeleBot(BOT_TOKEN)




alarm_enabled = True #managed by Telegram

sensor_states = {
    "zigbee2mqtt/Door_Lukas": None,
    "zigbee2mqtt/Window_Lukas": None
}

#---Telegram Commands---
@bot.message_handler(commands=['on'])
def alarm_an(message):
    global alarm_enabled
    if str(message.chat.id) == CHAT_ID:
        alarm_enabled = True
        bot.send_message(CHAT_ID, "🛡️ Alarm system ACTIVATED.")
        print(f"alarm enabled = {alarm_enabled}")

@bot.message_handler(commands=['off'])
def alarm_aus(message):
    global alarm_enabled
    if str(message.chat.id) == CHAT_ID:
        alarm_enabled = False
        bot.send_message(CHAT_ID, "🔓 Alarm System DEACTIVATED.")
        print(f"alarm enabled = {alarm_enabled}")

@bot.message_handler(commands=['status'])
def status_check(message):
    if str(message.chat.id) == CHAT_ID:
        zustand = "ACTIVATED 🛡️" if alarm_enabled else "DEACTIVATED 🔓"
        # Erstellt eine Liste: "Door_Lukas: ZU", etc.
        details = ""
        for topic, state in sensor_states.items():
            name = topic.split('/')[-1]
            st_text = "CLOSED 🔒" if state else "OPEN 🔓"
            details += f"{name}: {st_text}\n"
        bot.send_message(CHAT_ID, f"Status: {zustand}\n\n{details}")

def on_message(client, userdata, msg):
    global sensor_states, alarm_enabled, last_change_time

    try:
        topic = msg.topic
        payload = json.loads(msg.payload.decode())
        #complete raw data
        #print(data)

        new_status = payload.get("contact") #True = closed False = open
        print(f"new status: {new_status}")

        old_status = sensor_states.get(topic)
        print(f"old status: {old_status}")

        if new_status != old_status:
            sensor_states[topic] = new_status
            print("New Status detected -> message to Telegram")

            sensor_name = msg.topic.split("/")[-1]
            status_text = "Status: OPEN 🔓" if new_status is False else "Status: CLOSED 🔒"

            if alarm_enabled == True:
                message = f"🚨 ALARM!\n{sensor_name}\nnew {status_text}!"
                bot.send_message(CHAT_ID, message)

        print(sensor_states)


    except Exception as e:
        print(f"Error while Parsing {e}")

# --- START ---
# Telegram Polling in den Hintergrund schieben
threading.Thread(target=bot.infinity_polling, daemon=True).start()

# MQTT Client Setup
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(MQTT_BROKER, 1883, 60)

for t in TOPICS:
    client.subscribe(t)

print("System started waiting for sensors...")
client.loop_forever()
