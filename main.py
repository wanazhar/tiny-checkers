import json,os
from http.client import HTTPConnection

S={(x,y):1<<(y*9+1)//2+x//2 for y in range(8) for x in range(y%2,8,2)}
B=tuple(S.values())
F=sum(B)
D=(4,5,-4,-5)
J=[[() for _ in range(36)] for _ in range(2)]
A=[0]*4
H=[0]*4
for (x,y),b in S.items():
 for i,(dx,dy) in enumerate(((-1,1),(1,1),(1,-1),(-1,-1))):
  m=S.get((x+dx,y+dy),0)
  t=S.get((x+2*dx,y+2*dy),0)
  if m:
   A[i]|=b
  if t:
   H[i]|=b
   J[i//2][b.bit_length()-1]+=((m,t),)

R=(sum(B[-4:]),sum(B[:4]))
C=sum(b for (x,y),b in S.items() if 1<x<6 and 1<y<6)
E=sum(b for (x,y),b in S.items() if x in (0,7) or y in (0,7))
G=(sum(B[20:]),sum(B[:12]))

def jumps(s,o,f,ds,r):
 found=False
 if not s&r:
  for m,t in ds[s.bit_length()-1]:
   if m&o and t&f:
    found=True
    yield from jumps(t,o^m,f^s^t|m,ds,r)
 if not found:
  yield s,o

def moves(u,v,k,c,f,o,b):
 out=[]
 if b:
  while b:
   s=b&-b
   b^=s
   king=k&s
   for t,left in jumps(s,o,f,JK if king else J[c],0 if king else R[c]):
    out.append((s,t,o^left))
 else:
  h,j,l,m=A
  for us,d in zip((u&h&(f>>4),u&j&(f>>5),v&l&(f<<4),v&m&(f<<5)),D):
   while us:
    s=us&-us
    us^=s
    out.append((s,s<<d if d>0 else s>>-d,0))
 return out

JK=[a+b for a,b in zip(*J)]
N=10000
tt={}

def value(p,o,k,c):
 a,b=p&~k,o&~k
 v=100*(p.bit_count()-o.bit_count())+78*((p&k).bit_count()-(o&k).bit_count())
 v+=6*((p&C).bit_count()-(o&C).bit_count())-5*((p&k&E).bit_count()-(o&k&E).bit_count())
 v+=12*((a&G[c]).bit_count()-(b&G[1-c]).bit_count())
 v+=5*((a&R[1-c]).bit_count()-(b&R[c]).bit_count())
 return v+v*(24-(p|o).bit_count())//144

class Limit(Exception):pass

def search(p,o,k,c,n,d,a,b):
 global nodes
 nodes-=1
 if nodes<0:raise Limit
 if n==40:return 0
 orig=a
 e=tt.get(key:=p|o<<36|k<<72|c<<108|n<<109) if d>0 else None
 if e:
  depth,v,flag,pv=e
  if depth>=d and (flag==0 or flag==1 and v>=b or flag==-1 and v<=a):
   return v
 else:pv=None
 f=F^(p|o)
 u,v=(p&k,p) if c else (p,p&k)
 h,j,l,m=H
 caps=u&h&(o>>4)&(f>>8)|u&j&(o>>5)&(f>>10)|v&l&(o<<4)&(f<<8)|v&m&(o<<5)&(f<<10)
 if d<=0 and not caps:
  if not (u&(A[0]&(f>>4)|A[1]&(f>>5)) or v&(A[2]&(f<<4)|A[3]&(f<<5))):
   return -N
  return value(p,o,k,c)
 ms=moves(u,v,k,c,f,o,caps)
 if not ms:return -N
 nd=d-(len(ms)>1)
 if len(ms)>1:
  ms.sort(key=lambda m:(m==pv)*100000+m[2].bit_count()*900+
          bool(m[1]&R[c] and not m[0]&k)*300+bool(m[1]&C),reverse=True)
 best=-2*N
 for i,m in enumerate(ms):
  s,t,z=m
  q,r,l=o^z,p^s^t,k&~(s|z)|(t if s&k or t&R[c] else 0)
  nc=0 if z else n+1
  if i:
   red=d>=4 and i>=4 and not z
   v=-search(q,r,l,1-c,nc,nd-red,-a-1,-a)
   if v>a and (red or v<b):
    v=-search(q,r,l,1-c,nc,nd,-b,-a)
  else:
   v=-search(q,r,l,1-c,nc,nd,-b,-a)
  if v>best:best,bm=v,m
  if v>a:a=v
  if a>=b:break
 if d>0:tt[key]=d,best,1 if best>=b else -(best<=orig),bm
 return best

def choose(g):
 global nodes,fuel
 options=g["legal_moves"]
 if len(options)==1 or not fuel:return options[0]
 board,side,n=g["position"].split()
 n,c=int(n),side=="w"
 p=sum(b for b,s in zip(B,board) if s.lower()==side)
 o=F^p^sum(b for b,s in zip(B,board) if s==".")
 k=sum(b for b,s in zip(B,board) if s.isupper())
 if len(tt)>100000:tt.clear()
 cap=nodes=min(fuel,max(3500,fuel//max(26,58-g["plies"]//4)),72000)
 key=p|o<<36|k<<72|c<<108|n<<109
 try:
  for d in range(1,26):
   if abs(search(p,o,k,c,n,d,-2*N,2*N))==N:break
 except Limit:pass
 fuel-=cap-max(0,nodes)
 best=tt[key][3]
 for name in options:
  path=[(ord(x)-97,int(y)-1) for x,y in zip(name[::2],name[1::2])]
  z=sum(S[(x+u)//2,(y+v)//2] for (x,y),(u,v) in zip(path,path[1:]) if abs(x-u)==2)
  if best==(S[path[0]],S[path[-1]],z):return name
 return options[0]

def run():
 global fuel
 conn=HTTPConnection(os.environ["MAKEFUN_ENV_URL"].split("://")[1])
 def post(route,data):
  conn.request("POST",route,json.dumps(data),{"Content-Type":"application/json"})
  return json.loads(conn.getresponse().read())
 while True:
  g=post("/game",{})
  if g["status"]=="done":return
  tt.clear()
  fuel=1650000
  while g["status"]=="your_move":
   g=post("/move",{"game":g["game"],"move":choose(g)})

if __name__=="__main__":run()
