# checkers-4k v2: negamax alpha-beta, iterative deepening to a FIXED node
# budget (never a clock), TT, capture quiescence, killer+history ordering,
# MVV capture order, house-shaped PST + endgame trade term.
import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
R=[i//4 for i in range(32)]
C=[(i%4)*2+R[i]%2 for i in range(32)]
NB=[[(r*4+(c-r%2)//2,dr,dc)for dr,dc in((1,-1),(1,1),(-1,-1),(-1,1))for r,c in((R[i]+dr,C[i]+dc),)if 0<=r<8 and 0<=c<8 and c%2==r%2]for i in range(32)]
T={};ND=0;BUD=18000;K=250;V=[0,0,2,4,7,11,16,0];K1=[0]*256;K2=[0]*256;H={}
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
 s=m=n=0
 for i,p in enumerate(b):
  if p=='.':continue
  n+=1;r=R[i];c=C[i];u=7-r if p in'wW'else r;v=7-c if p in'wW'else c
  if p in'bw':
   q=100+V[u]+(3 if 2<=u<6 and 2<=v<6 else 0)-(v in(0,7))+(8 if u==0 and v in(2,6) else 4 if u==0 and v==4 else 0)
   m+=100 if p=='b'else-100
  else:
   q=K+3*(min(v,7-v)+min(u,7-u))-6
   m+=K if p=='B'else-K
  s+=q if p in'bB'else-q
 return s+m*(24-n)//96
def CV(b,x):
 return sum((3 if b[(R[a]+R[c])//2*4+((C[a]+C[c])//2-((R[a]+R[c])//2)%2)//2].isupper() else 1)for a,c in zip(x,x[1:])if abs(R[c]-R[a])==2)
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
 if z:m.sort(key=lambda x:(x!=t[3]if t else 1,-CV(b,x)))
 else:m.sort(key=lambda x:(x!=t[3]if t else 1,x[0]*32+x[-1]not in(K1[y],K2[y]),-H.get(x[0]*32+x[-1],0)))
 h=-99999;g=m[0];a0=a
 for x in m:
  v=-S(P(b,x),o,d-1 if d>0 else 0,-e,-a,y+1)
  if v>h:h,g=v,x
  if h>a:a=h
  if a>=e:
   if abs(R[x[1]]-R[x[0]])==1:
    j=x[0]*32+x[-1]
    if K1[y]!=j:K2[y]=K1[y];K1[y]=j
    H[j]=H.get(j,0)+d*d
   break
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
   o='w'if s=='b'else'b';h=-99999;g=m[0];q={}
   for x in m:
    v=-S(P(b,x),o,d-1,-99999,99999,1)
    q[x]=v
    if v>h:h,g=v,x
   p=g;m.sort(key=lambda x:-q[x])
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
