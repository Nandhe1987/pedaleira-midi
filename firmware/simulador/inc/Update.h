#pragma once
#include "Arduino.h"
#define UPDATE_SIZE_UNKNOWN 0xFFFFFFFF
struct UpdateC{ bool begin(size_t){return true;} size_t write(uint8_t*,size_t n){return n;} bool end(bool){return true;} void abort(){} bool hasError(){return false;} const char* errorString(){return "";} void printError(SerialC&){} };
extern UpdateC Update;
