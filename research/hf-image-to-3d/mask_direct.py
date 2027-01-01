import onnxruntime as ort,numpy as np
from PIL import Image
from pathlib import Path
print('imports',flush=True);ort.disable_telemetry_events()
s=Image.open('otis-front-original-crop.png').convert('RGB'); a=np.asarray(s.resize((320,320),Image.Resampling.LANCZOS));a=a/max(a.max(),1e-6);a=(a-np.array([.485,.456,.406]))/np.array([.229,.224,.225]);a=a.transpose(2,0,1)[None].astype('float32');opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
sess=ort.InferenceSession(str(Path('weights/u2netp.onnx').resolve()),sess_options=opts,providers=['CPUExecutionProvider']); print('session',flush=True);out=sess.run(None,{sess.get_inputs()[0].name:a})[0][0,0];print('inference',flush=True)
m=Image.fromarray(((out-out.min())/(out.max()-out.min())*255).astype('uint8')).resize(s.size,Image.Resampling.LANCZOS);m=m.point(lambda p:p if p>=16 else 0); ma=np.array(m); manual=np.array(Image.open('otis-mask.png')); yy,xx=np.indices(ma.shape); region=(xx < 126)&(yy>350)&(yy<411); ma[region]=np.maximum(ma[region],manual[region]); m=Image.fromarray(ma);fg=s.convert('RGBA');fg.putalpha(m);fg=fg.crop(m.getbbox());side=round(max(fg.size)/.85);canvas=Image.new('RGB',(side,side),(127,127,127));canvas.paste(fg,((side-fg.width)//2,(side-fg.height)//2),fg);canvas.save('otis-input-rembg.png');fg.save('otis-rgba-rembg.png')
