#include "rp.h"
static uint32_t ramHash(void){
 uint32_t v=2166136261u;const uint8_t *p=bus_wram();
 for(int i=0;i<65536;i++)v=(v^p[i])*16777619u;
 return v;
}
int rpBtn;
static void simulate(ng_input_t in,int silent){
 rpBtn=in.p1;
 static int16_t samples[8192];
 if(s_game->before_frame)s_game->before_frame();
 io_set_inputs(&in);
 run_frame();
 size_t n=audio_take_samples(samples,4096);
 if(!silent)platform_audio(samples,n);
 rpTick++;
}

static FILE *recording,*watching;
static char replayName[80];
static int check;
static int sessionInit(int headless){
#ifdef _WIN32
 rp.mode=getenv("TRAIN")?1:0;
 rp.secret=getenv("SECRET")?atoi(getenv("SECRET")):0;rp.stage=getenv("STAGE")?atoi(getenv("STAGE")):-1;
#endif
 check=getenv("RP_CHECK")?atoi(getenv("RP_CHECK")):0;
 snprintf(replayName,80,"duel-%d-%d-%d.rpl",ng_screen_w,rp.mode,!!getenv("KOF_CD"));
 rp.net=0;
 return 1;
}
static void finishTape(void){
 if(recording){fclose(recording);recording=NULL;}
 if(watching){fclose(watching);watching=NULL;}
 rpReplay=rpRecord=0;
}
static void sessionEnd(void){
 finishTape();

}
static void actions(void){
 int a=rpAction;rpAction=0;
 if(a==1){rpNoteSet(ng_state_save()?"Echec sauvegarde":"Sauvegarde OK");}
 if(a==2){finishTape();rpNoteSet(ng_state_load()?"Slot vide":"Charge");}
 if(a==3){
 if(recording){finishTape();rpNoteSet("Replay enregistre");return;}
 finishTape();recording=fopen(replayName,"wb");
 if(!recording||writeCore(recording)){finishTape();rpNoteSet("Echec replay");return;}
 rpRecord=1;rpNoteSet("REC");
 }
 if(a==4){
 if(watching){finishTape();rpNoteSet("Reprise");return;}
 finishTape();watching=fopen(replayName,"rb");
 if(!watching||readCore(watching)){finishTape();rpNoteSet("Aucun replay");return;}
 rpReplay=1;rpNoteSet("Lecture");
 }
}
typedef struct {ng_input_t pad;int stage,secret,track;uint32_t hash;} Tape;
static int sessionFrame(ng_input_t *input,int fast,int headless){

 if(rpAction)actions();
 if(rpPaused && !rpStepping)return 1;
 rpStepping=0;
 ng_input_t in=*input;
 int f=rpTick;
 if(rp.mode||rp.quick){
 if(f>=1300&&f<1305){in.coin1=1;if(rp.mode)in.coin2=1;}
 if(rp.mode&&f>=1350&&f<1355)in.coin2=1;
 if(f>=1500&&f<1506){in.start1=1;if(rp.mode)in.start2=1;}
 if(rp.mode&&f>=1600&&f<1606)in.start2=1;
 }
 if(rp.mode==1 && f>=1700 && !fightVisible() && !ng_r8(0x10a83a) && f%55<5)in.p2|=NG_A;
 if(rp.secret==1 && !fightVisible() && f>1650 && (ng_r8(0x10a850)==255||ng_r8(0x10a861)==255)){
 in.start1=1;in.start2=1;}
 if(check==1){
 if(f==2650)rpAction=3;
 if(f==2850)rpAction=3;
 if(f==3000){rpAction=4;check=2;}
 }
 Tape t={in,rp.stage,rp.secret,rp.track,0};
 if(watching){
 if(fread(&t,sizeof t,1,watching)!=1){finishTape();rpNoteSet("Fin du replay");}
 else{in=t.pad;rp.stage=t.stage;rp.secret=t.secret;rp.track=t.track;}
 }
 if(f>1650 && rp.stage>=0){ng_w8(0x10ebf9,rp.stage);ng_w8(0x10a7ea,rp.stage);}
 if(rp.secret==2 && f>=1700 && ng_r8(0x10a84e)!=255 && ng_r8(0x10a84e)<38 && ng_r8(0x10a84d)>0){
 ng_w8(0x10a84e,0x24);ng_w8(0x10a85a,ng_r8(0x10a85a)|1);
 }
#ifdef _WIN32
 if(getenv("FIGHTER")&&f>2020&&f<2350){ng_w8(0x10a84e,atoi(getenv("FIGHTER")));ng_w8(0x10a85f,atoi(getenv("FIGHTER2")));}
#endif
 if(f>1700 && rp.mode==1 && fightVisible()){
 ng_w16(0x10a83a,0x6000);
 for(int a=0x108100;a<=0x108300;a+=0x200){
 ng_w16(a+0x138,103);ng_w16(a+0x13e,103);ng_w16(a+0x146,103);
 ng_w8(a+0x1e3,3);ng_w8(a+0xe8,127);
 }
 }
 simulate(in,fast||headless);
 if(recording){t.hash=ramHash();if(fwrite(&t,sizeof t,1,recording)!=1)finishTape();else if(!(rpTick%60))fflush(recording);}
 if(watching&&t.hash!=ramHash()){fprintf(stderr,"DESYNC at %d\n",rpTick);finishTape();rpNoteSet("Replay desynchronise");}
 if(check && (rpTick==2850||rpTick==3000))fprintf(stderr,"CHECK %d %d %08x\n",check,rpTick,ramHash());
#ifndef _WIN32
 if(!headless)rpVideo(s_fb);
#else
 if(f==3050||f==6960)fprintf(stderr,"TEST %d hp=%d timer=%x stage=%d id=%d alt=%d pos=%d,%d pwr=%d\n",f,ng_r16(0x108238),ng_r8(0x10a83a),ng_r8(0x10a7ea),ng_r8(0x10a84e),ng_r8(0x10a85a),ng_r16(0x108118),ng_r16(0x108318),ng_r8(0x1082e3));
#endif
 return 1;
}
