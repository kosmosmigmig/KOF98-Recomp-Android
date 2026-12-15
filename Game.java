package local.rp.kof98;
import java.util.*;
import android.view.*;
import android.os.Bundle;
public class Game extends org.libsdl.app.SDLActivity{
 protected void onCreate(Bundle state){
 super.onCreate(state);
 WindowManager.LayoutParams p=getWindow().getAttributes();
 for(Display.Mode m:getDisplay().getSupportedModes())if(Math.abs(m.getRefreshRate()-120)<1){p.preferredDisplayModeId=m.getModeId();break;}
 getWindow().setAttributes(p);getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);}
 protected String[] getArguments(){
 int[] o=getIntent().getIntArrayExtra("opts");
 boolean test=getIntent().getBooleanExtra("test",false),lab=getIntent().getBooleanExtra("lab",false);
 if(test){o[0]=lab?1:0;o[3]=0;o[7]=lab?8:0;o[8]=lab?2:0;o[2]=1;}
 ArrayList<String> a=new ArrayList<>(Arrays.asList("--rom-path",getFilesDir().getAbsolutePath(),"--width",o[1]==1?"400":"320"));
 if(test)Collections.addAll(a,"--headless","--verify","--frames","9000","--input",getIntent().getBooleanExtra("duel",false)?"vs.txt":"play.txt");
 if(o[2]==1)a.add("cd");
 String profile="rp";for(int v:o)profile+=","+v;
 a.add(profile+","+getIntent().getIntExtra("p1",12816)+","+getIntent().getIntExtra("p2",12816));
 return a.toArray(new String[0]);}
 protected void onDestroy(){super.onDestroy();android.os.Process.killProcess(android.os.Process.myPid());}
}
