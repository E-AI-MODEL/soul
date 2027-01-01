import cv2,numpy as np
from PIL import Image,ImageFilter
src=Image.open('otis-front-original-crop.png').convert('RGB'); a=np.asarray(src); h,w=a.shape[:2]
# Approximate outer landmark polygon from owner reference. GrabCut refines it against local colors.
poly=np.array([[19,400],[19,389],[46,376],[92,366],[126,354],[132,325],[143,304],[127,283],[134,258],[143,231],[155,205],[125,189],[103,171],[91,148],[87,119],[84,100],[86,85],[96,74],[113,67],[128,43],[150,29],[176,21],[196,12],[220,19],[250,23],[275,14],[289,16],[301,33],[302,55],[291,74],[298,88],[315,112],[319,140],[320,164],[303,184],[283,200],[281,223],[300,258],[306,282],[295,302],[290,317],[309,332],[325,360],[325,394],[325,421],[284,423],[253,418],[234,415],[182,418],[158,420],[127,418],[118,407],[73,409],[31,411]],np.int32)
shape=np.zeros((h,w),np.uint8);cv2.fillPoly(shape,[poly],255)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17));inner=cv2.erode(shape,k)>0;outer=cv2.dilate(shape,k)>0
mask=np.full((h,w),cv2.GC_BGD,np.uint8);mask[outer]=cv2.GC_PR_BGD;mask[shape>0]=cv2.GC_PR_FGD;mask[inner]=cv2.GC_FGD
cv2.grabCut(cv2.cvtColor(a,cv2.COLOR_RGB2BGR),mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),3,cv2.GC_INIT_WITH_MASK)
alpha=((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD)).astype(np.uint8)*255
# Keep the connected principal shape only.
n,lab,stat,_=cv2.connectedComponentsWithStats(alpha); keep=1+int(np.argmax(stat[1:,cv2.CC_STAT_AREA]));alpha[lab!=keep]=0
m=Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(radius=.75)); fg=src.convert('RGBA');fg.putalpha(m);fg=fg.crop(m.getbbox());side=round(max(fg.size)/.85); canvas=Image.new('RGB',(side,side),(127,127,127));canvas.paste(fg,((side-fg.width)//2,(side-fg.height)//2),fg);canvas.save('otis-input.png');m.save('otis-mask.png')
