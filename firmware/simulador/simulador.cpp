#include "WiFi.h"
#include "Update.h"
#include "Arduino.h"
#include <iostream>
#include <sstream>
WiFiC WiFi; EspC ESP; UpdateC Update;
unsigned long simMillis=0; int simPins[64]; SerialC Serial; uint32_t simLeds[8]; char oledLinha[4][32]; int oledN; std::string simTx;
std::deque<uint8_t> simIn; std::vector<uint8_t> simOut;
const uint8_t u8g2_font_6x10_tr[1]={0},u8g2_font_ncenB14_tr[1]={0},u8g2_font_6x12_tr[1]={0},u8g2_font_7x13B_tr[1]={0};
#include "fw.cpp"
const int P[8]={13,14,27,26,25,33,32,18};
void run(unsigned long ms){ for(unsigned long t=0;t<ms;t+=5){ simMillis+=5; loop(); } }
void flush(){ printf("OUT"); for(auto b:simOut) printf(" %02X",b); printf("\n"); fflush(stdout); simOut.clear(); }
int main(int argc,char**argv){
  for(int i=0;i<64;i++) simPins[i]=HIGH;
  bool pc = argc>1 && std::string(argv[1])=="pc";
  if(pc) simPins[P[3]]=LOW;
  setup();
  if(pc){ simPins[P[3]]=HIGH; }
  else { blackboxDevice=new BLEAdvertisedDevice(); conectarNaBlackbox(); }
  run(400); simOut.clear();
  std::string line;
  while(std::getline(std::cin,line)){
    std::istringstream is(line); std::string cmd; is>>cmd;
    if(cmd=="T"){ std::string hx; while(is>>hx) simIn.push_back((uint8_t)strtol(hx.c_str(),0,16)); run(50); }
    else if(cmd=="B"){ int n; is>>n; simPins[P[n-1]]=LOW; run(60); simPins[P[n-1]]=HIGH; run(150); }
    else if(cmd=="R"){ int ms; is>>ms; run(ms); }
    else if(cmd=="OLED"){ printf("OLEDL %s|%s|%s\n", oledLinha[0], oledLinha[1], oledLinha[2]); }
    else if(cmd=="REBOOT"){ memset(nomes,0,sizeof(nomes)); setup(); if(!pc){conectarNaBlackbox();} run(400); simOut.clear(); }
    else if(cmd=="Q") break;
    flush();
  }
}
