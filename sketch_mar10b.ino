#include <LiquidCrystal.h>
#include <Keypad.h>
#include <DHT.h>

// 1. LCD Configuration (RS, E, D4, D5, D6, D7)
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

// 2. 4x4 Keypad Configuration
const byte ROWS = 4; 
const byte COLS = 4; 
char keys[ROWS][COLS] = {
  {'1','2','3','A'},
  {'4','5','6','B'},
  {'7','8','9','C'},
  {'*','0','#','D'}
};
byte rowPins[ROWS] = {9, 8, 7, 6}; 
byte colPins[COLS] = {13, A2, A3, A4}; 

Keypad keypad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

// 3. Sensor and LED Pins
const int ldrPin = A0;   
const int greenLed = 10; 
const int redLed = A5;   

// 4. DHT11 Configuration
#define DHTPIN A1        
#define DHTTYPE DHT11    
DHT dht(DHTPIN, DHTTYPE);

// Limits 
float tempLimit = 30.0;  
int lightLimit = 500; 
String inputString = ""; 

unsigned long previousMillis = 0;
const long interval = 2000; 
float tempC = 0.0; 
float hum = 0.0; 
float heatIndex = 0.0; 

void setup() {
  Serial.begin(9600);
  lcd.begin(16, 2);
  dht.begin(); 
  
  pinMode(greenLed, OUTPUT);
  pinMode(redLed, OUTPUT);
  
  lcd.print("Smart Room Init");
  lcd.setCursor(0, 1);
  lcd.print("FACULTY OF ENG"); 
  delay(3000);
  lcd.clear();
  

  Serial.println("Humidity,Temp(C),Light,TempLim,LightLim");
}

void loop() {
  int ldrValue = analogRead(ldrPin);

  unsigned long currentMillis = millis();
  if (currentMillis - previousMillis >= interval) {
    previousMillis = currentMillis;
    
    float newTemp = dht.readTemperature();
    float newHum = dht.readHumidity();
    
    if (!isnan(newTemp) && !isnan(newHum)) {
      tempC = newTemp;
      hum = newHum;
      
      
      heatIndex = dht.computeHeatIndex(tempC, hum, false);
    }
  }

  
  char key = keypad.getKey();
  if (key) {
    if (key >= '0' && key <= '9') {
      inputString += key;
      lcd.setCursor(0, 1);
      lcd.print("Val: "); lcd.print(inputString); lcd.print("      "); 
    } 
    else if (key == 'A') { 
      if (inputString.length() > 0) {
        tempLimit = inputString.toFloat();
        inputString = "";
        lcd.clear();
        lcd.print("Temp Lim Set!");
        delay(1000);
        lcd.clear();
      }
    } 
    else if (key == 'B') { 
      if (inputString.length() > 0) {
        lightLimit = inputString.toInt();
        inputString = "";
        lcd.clear();
        lcd.print("Light Lim Set!");
        delay(1000);
        lcd.clear();
      }
    } 
    else if (key == '*') { 
      inputString = "";
      lcd.clear();
    }
  }

  // New values display in LCD
  if(inputString == "") { 
    lcd.setCursor(0, 0);
    
    lcd.print("HI:"); lcd.print(heatIndex, 1); lcd.print(" L:"); lcd.print(ldrValue); lcd.print("   ");
    lcd.setCursor(0, 1);
    lcd.print("TL:"); lcd.print(tempLimit, 0); lcd.print(" LL:"); lcd.print(lightLimit); lcd.print("   ");
  }

  
  
  if (heatIndex >= tempLimit || ldrValue <= lightLimit) { 
    digitalWrite(redLed, HIGH);
    digitalWrite(greenLed, LOW);
  } else {
    digitalWrite(redLed, LOW);
    digitalWrite(greenLed, HIGH);
  }

  
  Serial.print(hum); Serial.print(",");
  Serial.print(tempC); Serial.print(",");
  Serial.print(ldrValue); Serial.print(",");
  Serial.print(tempLimit); Serial.print(",");
  Serial.println(lightLimit); 

  delay(50); 
}