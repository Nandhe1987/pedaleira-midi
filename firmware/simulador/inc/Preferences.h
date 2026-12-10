#pragma once
#include <map>
#include <string>
#include <vector>
#include <cstring>
struct Preferences{ std::map<std::string,int> m; std::map<std::string,std::vector<uint8_t>> blobs; void begin(const char*,bool){}
 int getInt(const char*k,int d){auto it=m.find(k);return it==m.end()?d:it->second;} void putInt(const char*k,int v){m[k]=v;}
 size_t getBytesLength(const char*k){auto it=blobs.find(k);return it==blobs.end()?0:it->second.size();}
 size_t getBytes(const char*k,void*buf,size_t n){auto it=blobs.find(k); if(it==blobs.end())return 0; size_t c=std::min(n,it->second.size()); memcpy(buf,it->second.data(),c); return c;}
 size_t putBytes(const char*k,const void*buf,size_t n){blobs[k]=std::vector<uint8_t>((const uint8_t*)buf,(const uint8_t*)buf+n); return n;} };
