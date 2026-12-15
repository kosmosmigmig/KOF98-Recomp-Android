#pragma once
#include <stdlib.h>
typedef struct {
 int mode,quick,stage,secret,filter,extended,panels,boxes,data,track,bgm,sfx,pad[2],net,slot;
} RpOptions;
extern RpOptions rp;
extern int rpAction,rpStepping,rpPaused,rpTick,rpReplay,rpRecord;
extern char rpNote[80];
int fightVisible(void);
void rpMusic(int);
void rpNoteSet(const char*);
void rpVideo(uint32_t *);
void rpMenuReset(void);
