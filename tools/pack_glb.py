import json,struct,sys,base64,numpy as np
src,dst=sys.argv[1],sys.argv[2]
d=open(src,'rb').read();jl=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+jl]);B=d[20+jl+8:]
CT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}
NC={'SCALAR':1,'VEC3':3,'VEC4':4}
def acc(i):
    a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];t=CT[a['componentType']];n=NC[a['type']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    arr=np.frombuffer(B,t,a['count']*n,o).reshape(a['count'],n) if n>1 else np.frombuffer(B,t,a['count'],o)
    if a.get('normalized'): arr=arr.astype(np.float32)/np.iinfo(t).max
    return arr
meta=[];out=bytearray()
def al(k):
    while len(out)%k: out.append(0)
for nd in J['nodes']:
    if 'mesh' not in nd: continue
    pr=J['meshes'][nd['mesh']]['primitives'][0]
    P=acc(pr['attributes']['POSITION']).astype(np.float32)+np.array(nd.get('translation',[0,0,0]),np.float32)
    Cc=acc(pr['attributes']['COLOR_0'])[:,:3]
    I=acc(pr['indices']).astype(np.uint32)
    m={'name':nd['name'].split('.')[0],'nv':len(P),'ni':len(I),'min':P.min(0).round(3).tolist(),'max':P.max(0).round(3).tolist()}
    al(4);m['p']=len(out);out+=np.round(P*256).astype(np.int16).tobytes()
    m['c']=len(out);out+=np.round(Cc*255).astype(np.uint8).tobytes()
    al(4);m['i']=len(out)
    if len(P)>65535: m['i32']=1;out+=I.tobytes()
    else: out+=I.astype(np.uint16).tobytes()
    meta.append(m)
json.dump({'meta':meta,'bin':base64.b64encode(bytes(out)).decode()},open(dst,'w'))
print(len(meta),len(out))
