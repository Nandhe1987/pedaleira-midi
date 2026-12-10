#pragma once
#include "Arduino.h"
#define U8G2_R0 0
#define U8X8_PIN_NONE 255
extern char oledLinha[4][32]; extern int oledN;
struct U8G2_SSD1306_128X64_NONAME_F_HW_I2C{ U8G2_SSD1306_128X64_NONAME_F_HW_I2C(int,int){}
 void begin(){} void setBusClock(long){} void clearBuffer(){oledN=0;} void setFont(const void*){}
 void drawStr(int,int,const char*s){ if(oledN<4) snprintf(oledLinha[oledN++],32,"%s",s);} void drawHLine(int,int,int){} void sendBuffer(){}
 int getStrWidth(const char*s){return 6*strlen(s);} };
extern const uint8_t u8g2_font_6x10_tr[],u8g2_font_ncenB14_tr[],u8g2_font_6x12_tr[],u8g2_font_7x13B_tr[];
