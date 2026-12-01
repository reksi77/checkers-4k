# checkers-4k: English draughts in <4KB. Negamax alpha-beta, iterative
# deepening to a FIXED node budget (never a clock), TT, capture quiescence.
import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
R=[i//4 for i in range(32)]
C=[(i%4)*2+R[i]%2 for i in range(32)]
NB=[[(r*4+(c-r%2)//2,dr,dc)for dr,dc in((1,-1),(1,1),(-1,-1),(-1,1))for r,c in((R[i]+dr,C[i]+dc),)if 0<=r<8 and 0<=c<8 and c%2==r%2]for i in range(32)]
T={};ND=0;BUD=18000
class A(Exception):pass
def J(b,i,p,f,w):
 o=[]
 for j,dr,dc in NB[i]:
  if b[j]in f and(p.isupper()or dr==w):
   for k,e,q in NB[j]:
    if e==dr and q==dc and b[k]=='.':
     q=b[:];q[j]=q[i]='.';q[k]=p
     if(p=='b'and R[k]==7)or(p=='w'and R[k]==0):o.append((i,k))
     else:
      s=J(q,k,p,f,w);o+=[(i,)+x for x in s]if s else[(i,k)]
 return o
def G(b,s):
 m='bB'if s=='b'else'wW';f='wW'if s=='b'else'bB';w=1 if s=='b'else-1;c=[]
 for i,p in enumerate(b):
  if p in m:c+=J(b,i,p,f,w)
 if c:return c
 o=[]
 for i,p in enumerate(b):
  if p in m:
   for j,dr,dc in NB[i]:
    if b[j]=='.'and(p.isupper()or dr==w):o.append((i,j))
 return o
def E(b):
 s=0
 for i,p in enumerate(b):
  n=4 if 2<=C[i]<6 else 0
  if p=='b':s+=100+7*R[i]+n+(8 if R[i]==0 else 0)+(12 if R[i]==6 else 0)
  elif p=='B':s+=250+n
  elif p=='w':s-=100+7*(7-R[i])+n+(8 if R[i]==7 else 0)+(12 if R[i]==1 else 0)
  elif p=='W':s-=250+n
 return s
def P(b,v):
 q=b[:];p=q[v[0]];q[v[0]]='.'
 for a,c in zip(v,v[1:]):
  if abs(R[c]-R[a])==2:
   r=(R[a]+R[c])//2;f=(C[a]+C[c])//2;q[r*4+(f-r%2)//2]='.'
 q[v[-1]]='B' if p=='b' and R[v[-1]]==7 else 'W' if p=='w' and R[v[-1]]==0 else p
 return q
def S(b,s,d,a,e,y):
 global ND
 ND+=1
 if ND>BUD:raise A
 o='w'if s=='b'else'b';k=(tuple(b),s);t=T.get(k)
 if t and t[0]>=d:
  if t[1]==0:return t[2]
  if t[1]==1 and t[2]>=e:return t[2]
  if t[1]==2 and t[2]<=a:return t[2]
 m=G(b,s)
 if not m:return-99999+y
 z=[x for x in m if abs(R[x[1]]-R[x[0]])==2]
 if d<=0 and not z:
  v=E(b);return (v if s=='b' else -v)+8
 m.sort(key=lambda x:(x!=t[3]if t else 1,-len(x)))
 h=-99999;g=m[0];a0=a
 for x in m:
  v=-S(P(b,x),o,d-1 if d>0 else 0,-e,-a,y+1)
  if v>h:h,g=v,x
  if h>a:a=h
  if a>=e:break
 T[k]=(d,1 if h>=e else 2 if h<=a0 else 0,h,g)
 return h
def D(b,s):
 global ND
 T.clear()
 m=G(b,s)
 if not m:return(0,)
 if len(m)==1:return m[0]
 ND=0;p=m[0]
 for d in range(2,21):
  try:
   o='w'if s=='b'else'b';h=-99999;g=m[0]
   for x in m:
    v=-S(P(b,x),o,d-1,-99999,99999,1)
    if v>h:h,g=v,x
   p=g
  except A:break
 return p
def post(q,y):
 r=urllib.request.Request(U+q,data=json.dumps(y).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(r)as z:return json.load(z)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  p=g["position"].split();b=list(p[0]);v=D(b,p[1]);m="".join(F[C[i]]+str(R[i]+1)for i in v)
  if m not in g["legal_moves"]:m=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":m})
 print(g["game"],g["outcome"],g["reason"],file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
