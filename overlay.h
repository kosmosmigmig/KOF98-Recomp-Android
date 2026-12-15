#include "rp.h"
#include <neogeorecomp/bus.h>
extern void rpScale(const uint32_t*,uint32_t*,int,int);

static int noteFrames;
static uint32_t scaled2[NG_MAX_SCREEN_W*NG_SCREEN_H*4];
static SDL_Texture *hq;
static void borders(uint32_t *fb,int x,int y,int w,int h,uint32_t c){
 int W=ng_screen_w;
 for(int u=x;u<x+w;u++)if(u>=0&&u<W){
 if(y>=0&&y<224)fb[y*W+u]=c;
 if(y+h-1>=0&&y+h-1<224)fb[(y+h-1)*W+u]=c;
 }
 for(int v=y;v<y+h;v++)if(v>=0&&v<224){
 if(x>=0&&x<W)fb[v*W+x]=c;
 if(x+w-1>=0&&x+w-1<W)fb[v*W+x+w-1]=c;}
}
static void caption(uint32_t*fb,int y,const char *s){
 int x=(ng_screen_w-strlen(s)*8)/2;
 for(int v=y-1;v<y+9;v++)for(int u=x-3;u<ng_screen_w-x+3;u++)
 if(u>=0&&u<ng_screen_w)fb[v*ng_screen_w+u]=0xff101529;
 for(;*s;s++,x+=8)for(int v=0;v<8;v++)for(int u=0;u<8;u++)if(x+u>=0&&x+u<ng_screen_w&&(font8x8_basic[*s&127][v]>>u)&1)
 fb[(y+v)*ng_screen_w+x+u]=0xffffd260;
}
static int collisions(uint32_t *fb,int a,int projectile){
 int x=(int16_t)ng_r16(a+0x18)-(int16_t)ng_r16(0x10b084)+(ng_screen_w-320)/2;
 int y=(int16_t)ng_r16(a+0x26)-16,dir=ng_r8(a+0x31)&1?-1:1,attack=0;
 for(int i=4;i>=0;i--){
 int b=a+0x90+i*5,id=ng_r8(b),rx=ng_r8(b+3),ry=ng_r8(b+4);
 if(!rx||!ry||rx>125||ry>125||id==255||(i==4?projectile:!(ng_r8(a+0x7c)&(1<<i))))continue;
 int hit=i<4&&id>=12&&id<=55;
 if(hit&&i==1)continue;
 attack|=hit;
 int cx=x+dir*(int8_t)ng_r8(b+1),cy=y+(int8_t)ng_r8(b+2);
 if(rp.boxes)borders(fb,cx-rx,cy-ry,rx*2,ry*2,i==4?0xffffde42:hit?0xffff3737:id<10?0xff33d8ff:0xff68f388);
 }
 return attack;
}
void rpVideo(uint32_t *fb){
 int W=ng_screen_w;
 if(fightVisible()){
 if(rp.boxes||rp.data){
 int hit=collisions(fb,0x108100,0);collisions(fb,0x108300,0);
 if(rp.boxes)for(int i=0;i<64;i++){int off=ng_r16(0x10bf24+2*i);if(!off)break;if(off>=0x8500&&off<0xfe00)collisions(fb,0x100000+off,1);}
 extern int rpBtn;
 static int active,last,startup,prev,tapped=-100,lastFrame;
 if(lastFrame+1!=rpTick){active=last=startup=prev=0;tapped=-100;}
 lastFrame=rpTick;
 if((rpBtn&~prev)&240)tapped=rpTick;
 prev=rpBtn;
 if(hit){if(!last){active=0;if(rpTick-tapped<90){startup=1+rpTick-tapped;tapped=-100;}}active++;}
 last=hit;
 if(rp.data){char msg[60];snprintf(msg,sizeof msg,"F %d  START %d  ACT %d  HITS %d",rpTick,startup,active,ng_r8(0x1084b0));caption(fb,60,msg);}
 }
 }else if(W==400 && rp.panels && rpTick>1450){
 /* Keep full stage layers. Only replace mirrored menu gutters when there
    is no active player object and the timer is stopped. */
 if(!ng_r8(0x10a83a)&&ng_r16(0x108238)==0)
 for(int y=0;y<224;y++)for(int u=0;u<40;u++){
 int v=12+u/3+(y/6+u)%5;
 uint32_t c=u==37?0xffd76034:0xff000000|(v<<16)|((v+3)<<8)|(v+20);
 fb[y*400+u]=fb[y*400+399-u]=c;
 }
 }
 if(rpNote[0]){noteFrames=90;}
 static char msg[72];
 if(rpNote[0]){snprintf(msg,sizeof msg,"%.32s",rpNote);rpNote[0]=0;}
 if(noteFrames>0){caption(fb,158,msg);noteFrames--;}
 if(rpRecord||rpReplay||rpPaused)caption(fb,1,rpRecord?"REC":rpReplay?"REPLAY":"PAUSE");
}
