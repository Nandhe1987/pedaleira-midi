#pragma once
#include "Arduino.h"
#include <functional>
#define HTTP_GET 0
#define HTTP_POST 1
enum { UPLOAD_FILE_START, UPLOAD_FILE_WRITE, UPLOAD_FILE_END, UPLOAD_FILE_ABORTED };
struct HTTPUpload{ int status; uint8_t* buf; size_t currentSize; };
struct ArgStr{ std::string v; long toInt(){return atol(v.c_str());} };
struct WebServer{ WebServer(int){} HTTPUpload u; void on(const char*,int,std::function<void()>){} void on(const char*,int,std::function<void()>,std::function<void()>){}
 void begin(){} void handleClient(){} void send(int,const char*,const char*){} HTTPUpload& upload(){return u;} bool hasArg(const char*){return true;} ArgStr arg(const char*){return {"100"};} };
