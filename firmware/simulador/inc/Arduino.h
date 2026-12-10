#pragma once
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <string>
#include <algorithm>
#include <cstddef>
inline size_t strnlen_s(const char*s,size_t m){size_t i=0;while(i<m&&s[i])i++;return i;}
#define HIGH 1
#define LOW 0
#define INPUT_PULLUP 2
extern unsigned long simMillis; extern int simPins[64];
inline unsigned long millis(){return simMillis;}
inline void delay(unsigned long ms){simMillis+=ms;}
inline int digitalRead(int p){return simPins[p];}
inline void pinMode(int,int){}
#define constrain(x,a,b) ((x)<(a)?(a):((x)>(b)?(b):(x)))
typedef int BaseType_t;
#define pdMS_TO_TICKS(x) (x)
inline void vTaskDelay(int){}
inline void xTaskCreatePinnedToCore(void(*)(void*),const char*,int,void*,int,void*,int){}
struct String{ std::string s; String(const char*c):s(c){} void toLowerCase(){for(auto&ch:s)ch=tolower(ch);} int indexOf(const char*x){auto p=s.find(x);return p==std::string::npos?-1:(int)p;} };
#include <deque>
#include <vector>
extern std::deque<uint8_t> simIn; extern std::vector<uint8_t> simOut;
struct SerialC{ void begin(int){}
 size_t write(const uint8_t*d,size_t n){ simOut.insert(simOut.end(), d, d+n); return n; }
 int available(){ return (int)simIn.size(); }
 int read(){ if(simIn.empty()) return -1; int b=simIn.front(); simIn.pop_front(); return b; }
 template<class...A> void printf(const char*f,A...a){} };
extern SerialC Serial;
