const int trigPin = 9; // Trig pin connected to digital pin 9
const int echoPin = 10; // Echo pin connected to digital pin 10
const int ledPin = 13; // LED connected to digital pin 13 (built-in LED)
const int threshold = 80; // Distance threshold in cm

long duration;
int distance;
bool wasClose = false;

void setup() {
  Serial.begin(9600);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(ledPin, OUTPUT);
  
  // Make sure trigger starts LOW
  digitalWrite(trigPin, LOW);
  delay(2000); // Longer startup delay
  
  Serial.println("HC-SR04 Test - LED will light when object detected");
  Serial.println("Distance threshold: 50cm");
  Serial.println("Starting...");
  Serial.println("READY");
}

void loop() {
  // Clear the trigPin and wait longer
  digitalWrite(trigPin, LOW);
  delayMicroseconds(5);
  
  // Trigger the sensor
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  
  // Read the echo with a timeout (30ms = ~5 meters max range)
  duration = pulseIn(echoPin, HIGH, 30000);
  
  // Calculate distance in cm
  distance = duration * 0.034 / 2;
  
  // Always print something so we know it's running
  Serial.print("Loop running... ");
  
  bool isClose = false;
  
  // Print to Serial Monitor for debugging
  if (duration == 0) {
    // Timeout - no echo received
    digitalWrite(ledPin, LOW);
    Serial.println("No echo / Timeout");
    isClose = false;
  } else if (distance > 0 && distance < 400) {
    Serial.print("Distance: ");
    Serial.print(distance);
    Serial.println(" cm");
    
    // Check if someone is close
    if (distance < threshold) {
      digitalWrite(ledPin, HIGH);
      Serial.println("someone's watching!");
      isClose = true;
    } else {
      digitalWrite(ledPin, LOW);
      isClose = false;
    }
  } else {
    // Out of range
    digitalWrite(ledPin, LOW);
    Serial.println("Out of range");
    isClose = false;
  }
  
  // Check if state changed
  if (isClose && !wasClose) {
    // Person just got close
    Serial.println("MOTION");
    wasClose = true;
  } else if (!isClose && wasClose) {
    // Person just left
    Serial.println("NO_MOTION");
    wasClose = false;
  }
  
  delay(500); // Longer delay between readings
}