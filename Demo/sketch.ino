#include <WiFi.h>
#include <PubSubClient.h>

// WiFi Credentials
const char* ssid = "Wokwi-GUEST";
const char* password = "";

const char* mqttServer = "test.mosquitto.org";
const int mqttPort = 1883;

#define LED 2          // Built-in LED (ESP32 / Wokwi)
#define ADCpin 14      // Valid ADC pin

WiFiClient espClient;
PubSubClient client(espClient);

void callback(char* topic, byte* payload, unsigned int length) {
  Serial.println("\n=== CALLBACK TRIGGERED ===");
  Serial.print("Topic: ");
  Serial.println(topic);
  Serial.print("Payload length: ");
  Serial.println(length);
  Serial.print("Message: ");
  
  String msg = "";
  for (int i = 0; i < length; i++) {
    Serial.print((char)payload[i]);
    msg += (char)payload[i];
  }
  Serial.println();
  Serial.print("Constructed string: '");
  Serial.print(msg);
  Serial.println("'");

  // Compare topic
  if (strcmp(topic, "LED") == 0) {
    Serial.println("Topic matched 'LED'!");
    
    msg.trim(); // Remove any whitespace
    
    if (msg == "ON") { 
      digitalWrite(LED, HIGH);
      Serial.println(">>> LED turned ON <<<"); 
    }
    else if (msg == "OFF") { 
      digitalWrite(LED, LOW);
      Serial.println(">>> LED turned OFF <<<");
    }
    else {
      Serial.print("Unknown command: '");
      Serial.print(msg);
      Serial.println("'");
    }
  } else {
    Serial.println("Topic did NOT match 'LED'");
  }
  Serial.println("=== CALLBACK END ===\n");
}
  
void reconnect()
{ 
  while(!client.connected())
  {
    Serial.println("Attempting MQTT connection...");
    
    if(client.connect("ESPClient_Wokwi_123"))
    {
        Serial.println("Connected to MQTT");
        
        if(client.subscribe("LED")) {
          Serial.println("Successfully subscribed to 'LED' topic");
        } else {
          Serial.println("Failed to subscribe to 'LED' topic");
        }
    }
    else
    {
        Serial.print("Failed, rc=");
        Serial.print(client.state());
        Serial.println(" try again in 5 seconds");
        delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  delay(100);
  
  Serial.println("\n\n=== ESP32 MQTT LED Control Starting ===");
  
  // Initialize pins first
  pinMode(ADCpin, INPUT);
  pinMode(LED, OUTPUT);
  digitalWrite(LED, LOW);
  Serial.println("Pins initialized, LED OFF");
  
  // Test LED
  Serial.println("Testing LED...");
  digitalWrite(LED, HIGH);
  delay(500);
  digitalWrite(LED, LOW);
  delay(500);
  Serial.println("LED test complete");
  
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) 
  {
    Serial.println("Connecting to WiFi...");
    delay(1000);   
  }
  Serial.println("WiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
    
  client.setServer(mqttServer, mqttPort);
  client.setCallback(callback);

  reconnect();
}

void loop() 
{
  if(!client.connected()) { 
    Serial.println("MQTT disconnected, reconnecting...");
    reconnect(); 
  }
  
  client.loop();
  
  // Read and publish ADC value
  int ADC1 = analogRead(ADCpin);
  int ValueToSend = 1000 * ADC1 * 5 / 4095;
  Serial.print("Publishing ADC value: ");
  Serial.println(ValueToSend);
  
  char payload[10];
  snprintf(payload, sizeof(payload), "%d", ValueToSend);
  
  if(client.publish("pubtopic", payload)) {
    Serial.println("Publish successful");
  } else {
    Serial.println("Publish failed");
  }
  
  delay(2000); // Increased delay to see messages clearly
}