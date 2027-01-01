# Minimal unkeyed BLAKE3, for Pages content IDs only. Verified with official empty and abc test vectors.
import struct
IV=[0x6A09E667,0xBB67AE85,0x3C6EF372,0xA54FF53A,0x510E527F,0x9B05688C,0x1F83D9AB,0x5BE0CD19]
PERM=[2,6,3,10,7,0,4,13,1,11,12,5,9,14,15,8]
MASK=0xffffffff
START,END,PARENT,ROOT=1,2,4,8
def rr(x,n):return ((x>>n)|(x<<(32-n)))&MASK
def compress(cv,m,counter,length,flags):
 s=list(cv)+IV[:4]+[counter&MASK,counter>>32,length,flags]
 def g(a,b,c,d,x,y):
  s[a]=(s[a]+s[b]+x)&MASK;s[d]=rr(s[d]^s[a],16);s[c]=(s[c]+s[d])&MASK;s[b]=rr(s[b]^s[c],12)
  s[a]=(s[a]+s[b]+y)&MASK;s[d]=rr(s[d]^s[a],8);s[c]=(s[c]+s[d])&MASK;s[b]=rr(s[b]^s[c],7)
 m=list(m)
 for _ in range(7):
  for j,(a,b,c,d) in enumerate([(0,4,8,12),(1,5,9,13),(2,6,10,14),(3,7,11,15),(0,5,10,15),(1,6,11,12),(2,7,8,13),(3,4,9,14)]):g(a,b,c,d,m[j*2],m[j*2+1])
  m=[m[j] for j in PERM]
 return [s[j]^s[j+8] for j in range(8)]+[s[j+8]^cv[j] for j in range(8)]
def words(b):return list(struct.unpack('<16I',b.ljust(64,b'\0')))
def cv(o):return compress(*o)[:8]
def chunk(b,index):
 chain=IV
 blocks=[b[i:i+64] for i in range(0,len(b),64)] or [b'']
 for i,bl in enumerate(blocks):
  o=(chain,words(bl),index,len(bl),(START if i==0 else 0)|(END if i==len(blocks)-1 else 0))
  if i==len(blocks)-1:return o
  chain=cv(o)
def parent(a,b):return (IV,a+b,0,64,PARENT)
def digest(b):
 chunks=[b[i:i+1024] for i in range(0,len(b),1024)] or [b'']
 stack=[]
 for j,c in enumerate(chunks[:-1]):
  current=cv(chunk(c,j));total=j+1
  while total%2==0:
   current=cv(parent(stack.pop(),current));total//=2
  stack.append(current)
 output=chunk(chunks[-1],len(chunks)-1)
 while stack:output=parent(stack.pop(),cv(output))
 ch,m,_,n,flags=output
 return struct.pack('<16I',*compress(ch,m,0,n,flags|ROOT))[:32]
if __name__=='__main__':
 assert digest(b'').hex()=='af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262'
 assert digest(b'abc').hex()=='6437b3ac38465133ffb63b75273a8db548c558465d79db03fd359c6cd5bd9d85'
 print('BLAKE3 vectors passed')
