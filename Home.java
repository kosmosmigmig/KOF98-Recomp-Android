package local.rp.kof98;
import android.app.*;
import android.content.*;
import android.widget.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.view.*;
import android.os.*;
import java.io.*;
public class Home extends Activity{
 SharedPreferences prefs;
 LinearLayout page;
 Button play;
 TextView help;
 boolean ready;
 String[] keys={"mode","wide","cd","quick","filter","bar","panel","stage","special","boxes","frame","music","bgm","sfx"};
 int[] defaults={0,1,1,1,0,0,1,0,0,0,0,0,10,10};
 int[] opts=defaults.clone();
 String[] titles={"Mode","Format","Son","Démarrage","Image","Vie","Marges menus","Stage","Équipe","Hitboxes","Compteur","Piste CD","Volume CD","Audio jeu"};
 String[][] values={{"Arcade","Entraînement","Versus local"},{"4/3","16/9"},{"MVS","Neo Geo CD"},{"Normal","Rapide"},{"Pixels","Scanlines","CRT","xBRZ 2×"},{"Standard","Étendue"},{"Origine","Unies"},{"Auto","1","2","3","4","5","6","7","8","9"},{"Normale","Variantes EX","Omega J1"},{"Non","Oui"},{"Non","Oui"},new String[40],new String[11],new String[11]};
 String[] tips={"En entraînement, choisis les deux équipes. J2 reste contrôlable.","Le 16/9 étend aussi la zone de combat.","Les voix et les effets proviennent du jeu arcade.","Le mode rapide avance le BIOS et ajoute un crédit.","Le filtre xBRZ demande plus de puissance.","En 16/9, prolonge les barres vers le chrono.","Remplace les bords miroir des menus par un cadre.","Le stage choisi est utilisé à chaque combat.","EX active les variantes disponibles. Omega remplace le premier choix de J1.","Rouge • attaque     Bleu • vulnérabilité     Jaune • collision","F • image     ACT • activité     GAP • intervalle     HITS • combo","Force un morceau pendant le combat en mode CD.","Volume de la musique CD.","Voix et effets, ou tout le son en mode MVS."};
 int dp(int x){return Math.round(x*getResources().getDisplayMetrics().density);}
 TextView label(String t,int size,int color){
 TextView v=new TextView(this);v.setText(t);v.setGravity(17);v.setTextSize(size);v.setTextColor(color);return v;}
 void paint(Button b,boolean selected,boolean hot){
 GradientDrawable g=new GradientDrawable();g.setColor(hot?0xffdc422a:selected?0xff343b5b:0xff202638);
 g.setCornerRadius(dp(7));g.setStroke(dp(2),selected?0xffffd477:0xff34394a);b.setBackground(g);b.setTextColor(0xfffff5e1);}
 Button btn(String t,boolean hot){
 Button b=new Button(this);b.setText(t);b.setTextSize(14);b.setSingleLine();b.setAllCaps(false);b.setTypeface(Typeface.DEFAULT_BOLD);
 b.setPadding(dp(6),0,dp(6),0);b.setOnFocusChangeListener((v,f)->paint(b,f,hot));paint(b,false,hot);return b;}
 void settings(int n,Button b,int dir){
 opts[n]=(opts[n]+dir+values[n].length)%values[n].length;
 b.setText(titles[n]+"   ·   "+values[n][opts[n]]);
 prefs.edit().putInt(keys[n],opts[n]).apply();help.setText(tips[n]);}
 void row(LinearLayout r,int n){
 Button b=btn("",false);settings(n,b,0);
 b.setOnClickListener(v->settings(n,b,1));b.setOnLongClickListener(v->{settings(n,b,-1);return true;});
 b.setOnFocusChangeListener((v,f)->{paint(b,f,false);if(f)help.setText(tips[n]);});
 b.setOnKeyListener((v,key,e)->{if(key==KeyEvent.KEYCODE_BUTTON_X||key==KeyEvent.KEYCODE_BUTTON_Y){if(e.getAction()==0)settings(n,b,key==KeyEvent.KEYCODE_BUTTON_X?-1:1);return true;}return false;});
 LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(37),1);lp.setMargins(dp(4),dp(3),dp(4),dp(3));r.addView(b,lp);}
 void pad(int who){
 String[] names={"A","B","X","Y","R3"};int[] code={0,1,2,3,8};
 String k="map"+who;int[] m={prefs.getInt(k,0x3210)};
 LinearLayout p=new LinearLayout(this);p.setOrientation(1);
 for(int j=0;j<4;j++){final int a=j;Button b=btn("",false);
 Runnable caption=()->{int i=0;while(i<4&&code[i]!=((m[0]>>(4*a))&15))i++;b.setText("Neo Geo "+(char)(65+a)+"   →   "+names[i]);};
 caption.run();b.setOnClickListener(v->{int i=0;while(i<4&&code[i]!=((m[0]>>(4*a))&15))i++;m[0]=m[0]&~(15<<(4*a))|code[(i+1)%5]<<(4*a);caption.run();});p.addView(b);}
 new AlertDialog.Builder(this).setTitle("Manette J"+who+"  ·  disposition SDL").setView(p).setPositiveButton("Enregistrer",(d,i)->prefs.edit().putInt(k,m[0]).apply()).setNeutralButton("Par défaut",(d,i)->prefs.edit().putInt(k,0x3210).apply()).setNegativeButton("Annuler",null).show();}
 void go(boolean test){
 if(!ready)return;
 Intent game=new Intent(this,Game.class).putExtra("opts",opts).putExtra("p1",prefs.getInt("map1",0x3210)).putExtra("p2",prefs.getInt("map2",0x3210));
 if(test)game.putExtra("test",true).putExtra("duel",getIntent().getBooleanExtra("duel",false)).putExtra("lab",getIntent().getBooleanExtra("lab",false));
 startActivity(game);}
 public void onWindowFocusChanged(boolean f){super.onWindowFocusChanged(f);if(f)getWindow().getDecorView().setSystemUiVisibility(5894);}
 public void onCreate(Bundle state){
 super.onCreate(state);prefs=getSharedPreferences("options12",0);
 values[11][0]="Auto";for(int i=1;i<40;i++)values[11][i]=""+(i+1);
 for(int i=0;i<11;i++)values[12][i]=values[13][i]=(10*i)+" %";
 for(int i=0;i<opts.length;i++)opts[i]=prefs.getInt(keys[i],defaults[i]);
 page=new LinearLayout(this);page.setOrientation(1);page.setGravity(17);page.setPadding(dp(18),dp(9),dp(18),dp(9));
 page.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{0xff271929,0xff0c1020,0xff142639}));setContentView(page);
 TextView t=label("THE KING OF FIGHTERS ’98",26,0xffffefcf);t.setTypeface(Typeface.DEFAULT,3);page.addView(t);
 page.addView(label("N E O   G E O    /    R P 6      •      1.2",11,0xffff9464));
 help=label("",12,0xffcbd3eb);help.setMinLines(2);
 ScrollView sv=new ScrollView(this);LinearLayout rows=new LinearLayout(this);rows.setOrientation(1);sv.addView(rows);page.addView(sv,new LinearLayout.LayoutParams(-1,0,1));
 for(int n=0;n<15;n+=3){
 LinearLayout r=new LinearLayout(this);r.setGravity(17);rows.addView(r);
 for(int j=n;j<n+3&&j<14;j++)row(r,j);}
 LinearLayout pads=new LinearLayout(this);rows.addView(pads);for(int who0=1;who0<=2;who0++){final int who=who0;Button b=btn("Manette J"+who,false);b.setOnClickListener(v->pad(who));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(37),1);lp.setMargins(dp(4),dp(3),dp(4),dp(3));pads.addView(b,lp);}
 page.addView(help);play=btn("Préparation…",true);page.addView(play,new LinearLayout.LayoutParams(dp(320),dp(42)));
 play.setOnClickListener(v->go(false));play.setOnFocusChangeListener((v,f)->{paint(play,f,true);if(f)guide();});guide();play.requestFocus();
 new Thread(()->{
 try{byte[] buf=new byte[131072];
 for(String f:getAssets().list("")){
 if(!f.contains(".")||f.endsWith(".ogg"))continue;
 File to=new File(getFilesDir(),f),tmp=new File(getFilesDir(),f+".part");
 try(InputStream in=getAssets().open(f)){
 if(to.exists()&&to.length()==in.available())continue;
 try(OutputStream out=new FileOutputStream(tmp)){int n;while((n=in.read(buf))>0)out.write(buf,0,n);}
 if(!tmp.renameTo(to))throw new IOException(f);
 }}
 runOnUiThread(()->{ready=true;play.setText("Jouer");if(getIntent().getBooleanExtra("test",false))go(true);});
 }catch(Exception e){runOnUiThread(()->help.setText(e.toString()));}
 }).start();}
 void guide(){help.setText("X / Y   ·   régler       L1   ·   crédit       Start   ·   jouer       R1   ·   pause       L3   ·   image suivante");}
}
