#pragma once
#include "Arduino.h"
extern std::string simTx;
struct BLEUUID{BLEUUID(const char*){}};
struct BLEAddress{std::string toString(){return "";}};
struct BLEAdvertisedDevice{ std::string getName(){return "";} bool haveServiceUUID(){return false;} bool isAdvertisingService(BLEUUID){return false;} BLEAddress getAddress(){return {};} int getRSSI(){return 0;} };
struct BLEAdvertisedDeviceCallbacks{ virtual void onResult(BLEAdvertisedDevice)=0; };
struct BLEClient; struct BLEClientCallbacks{ virtual void onConnect(BLEClient*)=0; virtual void onDisconnect(BLEClient*)=0; };
struct BLERemoteCharacteristic{ bool canNotify(){return true;} bool canWriteNoResponse(){return true;}
 void registerForNotify(void(*)(BLERemoteCharacteristic*,uint8_t*,size_t,bool)){}
 void writeValue(uint8_t*d,size_t n,bool){ char b[16]; if((d[2]&0xF0)==0xC0) snprintf(b,16,"PC%d ",d[3]); else snprintf(b,16,"CC%d=%d ",d[3],d[4]); simTx+=b; } };
struct BLERemoteService{ BLERemoteCharacteristic* getCharacteristic(BLEUUID){static BLERemoteCharacteristic c; return &c;} };
struct BLEClient{ void setClientCallbacks(BLEClientCallbacks*){} bool connect(BLEAdvertisedDevice*){return true;} void disconnect(){} bool isConnected(){return true;} BLERemoteService* getService(BLEUUID){static BLERemoteService s; return &s;} };
struct BLEScan{ void stop(){} void start(int,bool){} void clearResults(){} void setAdvertisedDeviceCallbacks(BLEAdvertisedDeviceCallbacks*){} void setActiveScan(bool){} void setInterval(int){} void setWindow(int){} };
struct BLEDevice{ static void init(const char*){} static BLEScan* getScan(){static BLEScan s; return &s;} static BLEClient* createClient(){static BLEClient c; return &c;} };
