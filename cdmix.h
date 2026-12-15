#include <SDL.h>
#include <android/log.h>
#include "rp.h"
#define STB_VORBIS_NO_STDIO
#define STB_VORBIS_NO_PUSHDATA_API
#include "stb_vorbis.inc"
static const int map[256]={
#include "cdmap.h"
};
static stb_vorbis *music;
static unsigned char *blob;
static int playing,skipCmd,fade,fadeTotal,signalSeen,at,count;
static short buffer[4096*2];
static unsigned long long cursor;
static void stopCD(void){
 if(music)stb_vorbis_close(music);
 free(blob);blob=NULL;music=NULL;playing=fade=fadeTotal=at=count=0;cursor=0;
}
static int playCD(int t){
 if(playing==t&&music&&!fade)return 1;
 stopCD();if(!t)return 0;
 char f[24];snprintf(f,sizeof f,"cd%02d.ogg",abs(t));
 SDL_RWops *file=SDL_RWFromFile(f,"rb");if(!file)return 0;
 int n=(int)SDL_RWsize(file);
 if(n<100||n>16000000){SDL_RWclose(file);return 0;}
 blob=malloc(n);int err=0;
 if(blob && SDL_RWread(file,blob,1,n)==(size_t)n) music=stb_vorbis_open_memory(blob,n,&err,NULL);
 SDL_RWclose(file);
 if(!music){stopCD();return 0;}
 playing=t;signalSeen=0;
 __android_log_print(4,"K98","CD %d opened",t);return 1;
}
void rpMusic(int t){if(getenv("KOF_CD"))playCD(t);}
static uint8_t cdCommand(uint8_t v){
 if(!getenv("KOF_CD")||s_use_bios_rom)return v;
 if(skipCmd){if(skipCmd==2 && music && v)fade=fadeTotal=NG_AUDIO_RATE*70/v;skipCmd=0;return v;}
 if(v>=0x15 && v<=0x1f){skipCmd=1;return v;}
 if(v==10){skipCmd=2;return v;}
 if(v==1||v==3||v==4||v==0x20||v==0x2e||v==0x2f||(v>=0x50&&v<=0x56))stopCD();
 int t=map[v]; if(!t)return v;
 if(rp.track>=2 && ((t>=13&&t<=38)||t==7))t=rp.track;
 return playCD(t)?0x20:v;
}
static int fill(void){
 if(at<count)return 1;
 count=stb_vorbis_get_samples_short_interleaved(music,2,buffer,8192);
 if(!count && playing>0 && stb_vorbis_seek_start(music)){
  count=stb_vorbis_get_samples_short_interleaved(music,2,buffer,8192);
  cursor%=NG_AUDIO_RATE;
 }
 at=0;if(!count){stopCD();return 0;}return 1;
}
static void mixCD(int16_t *out,size_t n){
 for(size_t i=0;i<n;i++){
  int ready=music&&fill();
  float gain=(fadeTotal?(float)fade/fadeTotal:1)*0.0048f*rp.bgm;
  for(int j=0;j<2;j++){
   int k=i*2+j,x=out[k]*rp.sfx/100;
   if(ready){int v=buffer[2*at+j];
    if(at+1<count)v+=(int)((buffer[2*at+j+2]-v)*(float)(cursor%NG_AUDIO_RATE)/NG_AUDIO_RATE);
    if(!signalSeen&&abs(v)>512){signalSeen=1;__android_log_print(4,"K98","PCM active %d",playing);}
    x+=(int)(v*gain);}
   out[k]=x>32767?32767:x< -32768?-32768:x;
  }
  if(ready){unsigned long long prev=cursor/NG_AUDIO_RATE;cursor+=48000;at+=cursor/NG_AUDIO_RATE-prev;if(fade&&!--fade)stopCD();}
 }
}
static int cdSnapshot(FILE *f,int write){
 struct { unsigned long long pos; int track,skipCmd,fade,total; } a={cursor,playing,skipCmd,fade,fadeTotal};
 if(write)return fwrite(&a,sizeof a,1,f)!=1;
 if(fread(&a,sizeof a,1,f)!=1)return 1;
 if(a.track!=playing||cursor!=a.pos){
   if(!a.track)stopCD();
   else if(playCD(a.track)){at=count=0;cursor=a.pos;if(!stb_vorbis_seek(music,(unsigned)(cursor/NG_AUDIO_RATE)))stopCD();}
 }
 skipCmd=a.skipCmd;fade=a.fade;fadeTotal=a.total;return 0;
}
