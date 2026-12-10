#pragma once
#include "Arduino.h"
#define WIFI_AP 2
struct IPAddress{ std::string toString(){return "192.168.4.1";} };
struct WiFiC{ void mode(int){} bool softAP(const char*,const char*){return true;} IPAddress softAPIP(){return {};} };
extern WiFiC WiFi;
struct EspC{ void restart(){} }; extern EspC ESP;
