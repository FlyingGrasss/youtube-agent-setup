import cv2, numpy as np, os
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def mask_for(name, frac, y0=192, y1=208, x0=130, x1=235):
    cap = cv2.VideoCapture(os.path.join(base, 'original clips', 'Elraenn', name + '.mp4'))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)*frac))
    ok, f = cap.read(); cap.release()
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    top = g[y0-2:y0+1].mean(axis=0); bot = g[y1:y1+3].mean(axis=0)
    bg = np.zeros_like(g)
    for y in range(g.shape[0]):
        if y <= y0: bg[y] = top
        elif y >= y1: bg[y] = bot
        else:
            a=(y-y0)/(y1-y0); bg[y]=top*(1-a)+bot*a
    d = np.clip((g-bg),0,255)
    roi = np.zeros_like(d); roi[y0-2:y1+4, x0:x1]=1
    m = ((d*roi)>12).astype(np.uint8)*255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((2,2),np.uint8))
    ys,xs = np.where(m>0)
    print(name, 'frac', frac, 'bbox', (xs.min(),ys.min(),xs.max(),ys.max()), 'px', len(xs))
    cv2.imwrite(os.path.join(base,'.harness',f'mask_{name}.png'), m)
    return m
for name,frac in [('1',0.5),('2',0.95)]:
    mask_for(name,frac)
