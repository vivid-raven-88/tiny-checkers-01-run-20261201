# Bitboard checkers: alpha-beta + TT + killers/history, fixed node budget.
import json,os,sys,urllib.request as u
U=os.environ['MAKEFUN_ENV_URL']
NM=[chr(97+(s%4)*2+(s//4)%2)+str(s//4+1)for s in range(32)]
D=((0,1),(2,3))
ST=[-1]*128;JP=[-1]*128
for s in range(32):
 r,f=s//4,(s&3)*2+(s//4&1)
 for d,(a,b) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  r1,f1=r+a,f+b
  if 0<=r1<8 and 0<=f1<8:ST[s*4+d]=r1*4+f1//2
  r2,f2=r+2*a,f+2*b
  if 0<=r2<8 and 0<=f2<8:JP[s*4+d]=r2*4+f2//2
MA=[0]*32;KG=[0]*32
for s in range(32):
 r,f=s//4,(s&3)*2+(s//4&1)
 a=(0,0,2,4,7,11,16,0)[r]
 if 2<=r<=5 and 2<=f<=5:a+=3
 a-=f in(0,7)
 a+=8*(r==0 and f in(2,6))+4*(r==0 and f==4)
 MA[s]=a;c=min(f,7-f)+min(r,7-r);KG[s]=3*c-6
MATE=100000;CAP=12000;NOD=0;BM=None
TT={};KL=[0]*256;HI=[0]*2048
def cr(sd,to):return sd==0 and to>27 or sd==1 and to<4
class Ab(Exception):pass
def ev(B,W,K,sd):
 s=0;n=0;m=B|W
 while m:
  l=m&-m;q=l.bit_length()-1;m^=l;n+=1
  v=1 if B>>q&1 else-1;t=q if v>0 else 31-q
  s+=v*(130+KG[t]if K>>q&1 else 100+MA[t])
 s+=s*(24-n)//128
 return s if sd==0 else -s
def jn(st,s,kg,sd,oc,th,tk,ph,mv):
 a=0
 for d in(range(4)if kg else D[sd]):
  md=ST[s*4+d]
  if md<0 or not th>>md&1:continue
  ld=JP[s*4+d]
  if ld<0 or oc>>ld&1:continue
  a=1;t=tk|1<<md
  if not kg and cr(sd,ld):mv.append((st,ld,t,ph+(ld,)))
  else:jn(st,ld,kg,sd,oc^1<<md,th^1<<md,t,ph+(ld,),mv)
 if not a and tk:mv.append((st,s,tk,ph))
def gen(B,W,K,sd):
 us=B if sd==0 else W;th=W if sd==0 else B;oc=B|W;mv=[]
 p=us
 while p:
  l=p&-p;s=l.bit_length()-1;p^=l
  jn(s,s,K>>s&1,sd,oc^1<<s,th,0,(s,),mv)
 if mv:
  return list({m[:3]:m for m in mv}.values())
 p=us
 while p:
  l=p&-p;s=l.bit_length()-1;p^=l
  kg=K>>s&1
  for d in(range(4)if kg else D[sd]):
   t=ST[s*4+d]
   if t>=0 and not oc>>t&1:mv.append((s,t,0,(s,t)))
 return mv
def mk(B,W,K,sd,m):
 fr,to,cp=m[0],m[1],m[2]
 if sd==0:B=B^1<<fr|1<<to;W&=~cp
 else:W=W^1<<fr|1<<to;B&=~cp
 K&=~cp
 if K>>fr&1:K^=1<<fr|1<<to
 elif cr(sd,to):K|=1<<to
 return B,W,K,sd^1
def pk(m):return m[0]|m[1]<<5|m[2]<<10
def srch(B,W,K,sd,dep,al,be,pl):
 global NOD,BM
 NOD+=1
 if NOD>CAP:raise Ab
 ky=B|W<<32|K<<64|sd<<96
 e=TT.get(ky)
 if e and e[0]>=dep:
  if e[1]==1:return e[2]
  if e[1]==2 and e[2]>=be:return e[2]
  if e[1]==3 and e[2]<=al:return e[2]
 mv=gen(B,W,K,sd)
 if not mv:return-MATE+pl
 cp=[m for m in mv if m[2]]
 if dep<=0:
  if not cp:return ev(B,W,K,sd)
  mv=cp
 if len(mv)==1:dep+=1
 tt=e[3]if e else 0
 def key(m):
  p=pk(m);v=(m[2].bit_count()+(m[2]&K).bit_count()*2)*100
  if p==tt:v+=1<<28
  if p==KL[pl*2]or p==KL[pl*2+1]:v+=1<<20
  if not K>>m[0]&1 and cr(sd,m[1]):v+=64
  return v+HI[sd*1024+m[0]*32+m[1]]
 mv.sort(key=key,reverse=True)
 bs=-MATE;bm=None;oa=al
 for m in mv:
  sc=-srch(*mk(B,W,K,sd,m),dep-1,-be,-al,pl+1)
  if sc>bs:bs=sc;bm=m
  if bs>al:al=bs
  if al>=be:
   if not m[2]:
    KL[pl*2+1]=KL[pl*2];KL[pl*2]=pk(m)
    HI[sd*1024+m[0]*32+m[1]]+=dep*dep
   break
 fl=3 if bs<=oa else 1 if bs<be else 2
 if len(TT)>1<<18:TT.clear()
 TT[ky]=(dep,fl,bs,pk(bm)if bm else 0)
 if pl==0:BM=bm
 return bs
def parse(p):
 s=p[:32];B=W=K=0
 for i,c in enumerate(s):
  if c=='b':B|=1<<i
  elif c=='B':B|=1<<i;K|=1<<i
  elif c=='w':W|=1<<i
  elif c=='W':W|=1<<i;K|=1<<i
 return B,W,K,0 if p[33]=='b' else 1
def choose(g):
 global NOD,BM
 lg=g['legal_moves']
 if len(lg)<2:return lg[0]
 B,W,K,sd=parse(g['position'])
 BM=None
 for d in range(1,13):
  NOD=0
  try:srch(B,W,K,sd,d,-MATE,MATE,0)
  except Ab:break
 return ''.join(NM[s]for s in BM[3])if BM else lg[0]
def post(p,b):
 r=u.Request(U+p,data=json.dumps(b).encode(),headers={'content-type':'application/json'})
 try:
  with u.urlopen(r)as x:return json.load(x)
 except Exception:return{'_err':1}
while True:
 g=post('/game',{})
 if g.get('status')=='done':break
 while g.get('status')=='your_move':
  mv=choose(g)
  if mv not in g['legal_moves']:mv=g['legal_moves'][0]
  h=post('/move',{'game':g['game'],'move':mv})
  if h.get('_err'):
   h=post('/move',{'game':g['game'],'move':g['legal_moves'][0]})
   if h.get('_err'):sys.exit(1)
  g=h
 print(g['game'],g.get('outcome'),file=sys.stderr)
