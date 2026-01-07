///////////////////////////////////////////////////////////////////////////////
// File Name: soilMoistureMQTT.ino
//
// Description: This program reads analog voltage from a sensor on the M5StickC 
// Plus2, displays it on the device screen, and publishes the readings to an 
// MQTT broker. It also handles WiFi connection, MQTT reconnection, and 
// incoming messages with a callback function.
//
// Note: MQTT broker credentials and sensitive connection details have been 
// removed for security and privacy. Users will need to provide their own 
// broker information to run the system.
//
// Record of Revisions (Date | Author | Change):  
// 07/29/2024 | Rhys DeLoach | Initial creation
///////////////////////////////////////////////////////////////////////////////

#include <M5StickCPlus2.h>
#include <WiFi.h>
#include <PubSubClient.h>

#define ANALOG_PIN 33 // Read Pin

WiFiClient espClient;
PubSubClient client(espClient);

const char* ssid        = "REMOVED";
const char* password    = "REMOVED";
const char* mqtt_server = "REMOVED";

#define PUBLISH_INTERVAL 300000 // 5 minutes in milliseconds
unsigned long lastPublish = 0;

unsigned long lastMsg = 0;
#define MSG_BUFFER_SIZE (50)
char msg[MSG_BUFFER_SIZE];
int value = 0;

void setupWifi();
void callback(char* topic, byte* payload, unsigned int length);
void reConnect();

void setup() {
  auto cfg = M5.config();
  M5.begin(cfg); // Initialize M5StickC Plus2
  M5.Lcd.setRotation(0);
  M5.Lcd.fillScreen(TFT_BLACK);
  M5.Lcd.setTextColor(TFT_WHITE);
  M5.Lcd.setTextSize(2.5);

  Serial.begin(9600);

  setupWifi();
  client.setServer(mqtt_server, 1883); // Sets the server details.
    client.setCallback(callback); // Sets the message callback function.
}

void loop() {
    // Keep MQTT connection alive
    if (!client.connected()) {
        reConnect();
    }
    client.loop();

    // Read sensor
    float analogValue = analogRead(ANALOG_PIN);
    float V_Out = analogValue / 4095.0 * 3.3;

    // Display on M5StickC Plus2 screen (update frequently)
    static unsigned long lastScreenUpdate = 0;
    if (millis() - lastScreenUpdate > 1000) { // update screen every 1 second
        lastScreenUpdate = millis();
        M5.Lcd.fillScreen(TFT_BLACK);
        M5.Lcd.setCursor(0, 20);
        M5.Lcd.println("Voltage");
        M5.Lcd.println("Output:");
        M5.Lcd.print(V_Out);
        M5.Lcd.println("V");
    }

    // Publish to MQTT every 5 minutes
    if (millis() - lastPublish > PUBLISH_INTERVAL) {
        lastPublish = millis();
        char msg[MSG_BUFFER_SIZE];
        snprintf(msg, MSG_BUFFER_SIZE, "%0.2f", V_Out);
        M5.Lcd.setCursor(0, 80);
        M5.Lcd.print("Publishing: ");
        M5.Lcd.println(msg);
        client.publish("REMOVED", msg);
    }

    delay(100); // small delay to avoid busy looping
}

void setupWifi() {
    delay(10);
    M5.Lcd.printf("Connecting to %s", ssid);
    WiFi.mode(
        WIFI_STA); // Set the mode to WiFi station mode.
    WiFi.begin(ssid, password); // Start Wifi connection.

    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        M5.Lcd.print(".");
    }
    M5.Lcd.printf("\nSuccess\n");
}

void callback(char* topic, byte* payload, unsigned int length) {
    M5.Lcd.print("Message arrived [");
    M5.Lcd.print(topic);
    M5.Lcd.print("] ");
    for (int i = 0; i < length; i++) {
        M5.Lcd.print((char)payload[i]);
    }
    M5.Lcd.println();
}

void reConnect() {
    while (!client.connected()) {
        M5.Lcd.print("Attempting MQTT connection...");
        // Create a random client ID.
        String clientId = "M5Stack-";
        clientId += String(random(0xffff), HEX);
        // Attempt to connect.
        if (client.connect(clientId.c_str())) {
            M5.Lcd.printf("\nSuccess\n");
            // Once connected, publish an announcement to the topic.
            client.publish("M5Stack", "hello world");
            client.subscribe("M5Stack");
        } else {
            M5.Lcd.print("failed, rc=");
            M5.Lcd.print(client.state());
            M5.Lcd.println("try again in 5 seconds");
            delay(5000);
        }
    }
}
