import ctypes as C, json, os, sys
from pathlib import Path
from PIL import Image
E=C.CDLL('libEGL.so.1');G=C.CDLL('libGLESv2.so.2')
I=C.c_int;U=C.c_uint;F=C.c_float;P=C.c_void_p;B=C.c_ubyte;S=C.c_char_p;L=C.c_ssize_t
capture=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/nebula-gl-events.json').read_text())
W,H=capture['width'],capture['height']
out_dir=Path(sys.argv[2] if len(sys.argv)>2 else '/tmp/nebula-native')
out_dir.mkdir(parents=True,exist_ok=True)
def fn(lib,n,rest,*types):
 f=getattr(lib,n); f.restype=rest;f.argtypes=list(types);return f
def egl(n,rest,*types):return fn(E,'egl'+n,rest,*types)
def gl(n,rest,*types):return fn(G,'gl'+n[0].upper()+n[1:],rest,*types)
D=egl('GetPlatformDisplay',P,U,P,P)(0x31DD,None,None);a=I();b=I();assert egl('Initialize',U,P,C.POINTER(I),C.POINTER(I))(D,C.byref(a),C.byref(b))
assert egl('BindAPI',U,U)(0x30A0)
attrib=(I*17)(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,16,0x3026,0,0x3038)
conf=P();count=I();assert egl('ChooseConfig',U,P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I))(D,attrib,C.byref(conf),1,C.byref(count)) and count.value
surface=egl('CreatePbufferSurface',P,P,P,C.POINTER(I))(D,conf,(I*5)(0x3057,W,0x3056,H,0x3038))
context=egl('CreateContext',P,P,P,P,C.POINTER(I))(D,conf,None,(I*3)(0x3098,3,0x3038))
assert surface and context and egl('MakeCurrent',U,P,P,P,P)(D,surface,surface,context)
getstr=gl('getString',S,U);print(getstr(0x1F02),getstr(0x1F01),flush=True)
HND={};shaders={};checks=0
def cv(a):return HND[a['h']] if isinstance(a,dict) else a
def handles(a):return [cv(x) if x is not None else 0 for x in a]
simple={
'activeTexture':(U,), 'attachShader':(U,U),'bindBuffer':(U,U),'bindFramebuffer':(U,U),'bindRenderbuffer':(U,U),'bindTexture':(U,U),'bindVertexArray':(U,), 'blendFunc':(U,U), 'clear':(U,), 'depthMask':(B,), 'disable':(U,), 'drawArrays':(U,I,I),'drawArraysInstanced':(U,I,I,I),'enable':(U,), 'enableVertexAttribArray':(U,), 'framebufferRenderbuffer':(U,U,U,U),'framebufferTexture2D':(U,U,U,U,I), 'renderbufferStorage':(U,U,I,I),'texParameteri':(U,U,I),'uniform1f':(I,F),'uniform1i':(I,I),'uniform2f':(I,F,F),'uniform3f':(I,F,F,F),'useProgram':(U,),'vertexAttribDivisor':(U,U),'viewport':(I,I,I,I)}
funcs={k:gl(k,None,*v) for k,v in simple.items()}
geterr=gl('getError',U)
def log_shader(k,handle):
 status=I();typ=0x8B81 if k=='Shader' else 0x8B82
 gl('get'+k+'iv',None,U,U,C.POINTER(I))(handle,typ,C.byref(status))
 if not status.value:
  log=C.create_string_buffer(16000);gl('get'+k+'InfoLog',None,U,I,C.POINTER(I),P)(handle,len(log),None,log);raise RuntimeError(k+' failure: '+log.value.decode())
global_frame=0
for idx,(n,a,*out) in enumerate(capture['events']):
 ret=out[0] if out else None
 if n=='snapshot':
  gl('finish',None)()
  pixels=(B*(W*H*4))();gl('readPixels',None,I,I,I,I,U,U,P)(0,0,W,H,0x1908,0x1401,pixels)
  im=Image.frombytes('RGBA',(W,H),bytes(pixels)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB');im.save(out_dir / ('nebula-'+a[0]+'.png'));print('Rendered',a[0],flush=True);continue
 if n in funcs:funcs[n](*handles(a))
 elif n in ('createShader','createProgram'):
  h=gl(n,U,*([U] if n=='createShader' else []))(*a);HND[ret['h']]=h
 elif n.startswith('create'):
  u=U();gl('gen'+n[6:]+'s',None,I,C.POINTER(U))(1,C.byref(u));HND[ret['h']]=u.value
 elif n.startswith('delete') and n!='deleteShader':
  v=U(cv(a[0]));gl('delete'+n[6:]+'s',None,I,C.POINTER(U))(1,C.byref(v))
 elif n=='deleteShader':gl(n,None,U)(cv(a[0]))
 elif n=='shaderSource':
  h= cv(a[0]);src=S(a[1].encode());gl(n,None,U,I,C.POINTER(S),P)(h,1,C.byref(src),None)
 elif n in ('compileShader','linkProgram'):
  h=cv(a[0]);gl(n,None,U)(h);log_shader('Shader' if n=='compileShader' else 'Program',h);checks+=1
 elif n in ('getShaderParameter','getProgramParameter','getShaderInfoLog','getProgramInfoLog','getError'): pass
 elif n=='getUniformLocation': HND[ret['h']]=gl(n,I,U,S)(cv(a[0]),a[1].encode())
 elif n=='bufferData':
  data=a[1];arr=(F*len(data))(*data) if isinstance(data,list) else None;length=len(data)*4 if isinstance(data,list) else data;gl(n,None,U,L,P,U)(a[0],length,arr,a[2])
 elif n=='bufferSubData':
  arr=(F*len(a[2]))(*a[2]);gl(n,None,U,L,L,P)(a[0],a[1],len(a[2])*4,arr)
 elif n=='vertexAttribPointer':gl(n,None,U,I,U,B,I,P)(*a[:5],P(a[5]))
 elif n=='texImage2D':gl(n,None,U,I,I,I,I,I,U,U,P)(*a[:8],None)
 elif n=='checkFramebufferStatus':assert gl(n,U,U)(a[0])==0x8CD5
 elif n=='clearDepth':gl('clearDepthf',None,F)(a[0])
 elif n=='uniformMatrix4fv':
  ar=(F*len(a[2]))(*a[2]);gl(n,None,I,I,B,C.POINTER(F))(cv(a[0]),len(ar)//16,a[1],ar)
 elif n in ('uniform3fv','uniform4fv'):
  ar=(F*len(a[1]))(*a[1]);gl(n,None,I,I,C.POINTER(F))(cv(a[0]),len(ar)//int(n[7]),ar)
 else:raise Exception('Unimplemented '+n)
 err=geterr()
 if err:raise RuntimeError(f'GL error 0x{err:x} after call {idx} {n} args {str(a)[:180]}')
print(f'OK: {checks} shader/program compile-link checks; no GL errors',flush=True)
