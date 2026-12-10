#pragma once
#include "Arduino.h"
#define NEO_GRB 0
#define NEO_KHZ800 0
extern uint32_t simLeds[8];
struct Adafruit_NeoPixel{ Adafruit_NeoPixel(int,int,int){} void begin(){} void setBrightness(int){}
 void clear(){memset(simLeds,0,sizeof(simLeds));} void setPixelColor(int i,uint32_t c){simLeds[i]=c;} void show(){}
 static uint32_t Color(uint8_t r,uint8_t g,uint8_t b){return (r<<16)|(g<<8)|b;} };
