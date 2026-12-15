#include "xbrz.h"
extern "C" void rpScale(const uint32_t* src,uint32_t* dst,int w,int h){
 xbrz::scale(2,src,dst,w,h,xbrz::ColorFormat::RGB);
}
