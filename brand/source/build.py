"""Draws the Zero8 typeface and logos. Run: pip install fonttools brotli skia-pathops; python build.py"""
import math, os
import pathops
from pathops import Path, op, PathOp
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CAP, XH, ASC, DESC, OV = 700, 520, 740, -200, 10
T = math.tan(math.radians(22))     # the Zero8 lean: every bar and terminal uses it
K = .57                            # slightly squarer than a circle
BIG = 3000

# ---------- shape helpers ----------
def poly(*p):
    P = Path(); q = P.getPen()
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1])) < 0: p = p[::-1]
    q.moveTo(p[0]); [q.lineTo(a) for a in p[1:]]; q.closePath(); return P
def rect(x0, y0, x1, y1): return poly((x0,y0),(x1,y0),(x1,y1),(x0,y1))
def rr(x0, y0, x1, y1, rx, ry=None):
    ry = rx if ry is None else ry
    rx, ry = max(1, min(rx, (x1-x0)/2)), max(1, min(ry, (y1-y0)/2)); a, b = rx*(1-K), ry*(1-K)
    P = Path(); q = P.getPen(); q.moveTo((x0+rx, y0))
    for l, c1, c2, e in [((x1-rx,y0),(x1-a,y0),(x1,y0+b),(x1,y0+ry)), ((x1,y1-ry),(x1,y1-b),(x1-a,y1),(x1-rx,y1)),
                         ((x0+rx,y1),(x0+a,y1),(x0,y1-b),(x0,y1-ry)), ((x0,y0+ry),(x0,y0+b),(x0+a,y0),(x0+rx,y0))]:
        q.lineTo(l); q.curveTo(c1, c2, e)
    q.closePath(); return P
def U(*p):
    r = p[0]
    for a in p[1:]: r = op(r, a, PathOp.UNION)
    return r
def D(a, *b):
    for c in b: a = op(a, c, PathOp.DIFFERENCE)
    return a
def I(a, b): return op(a, b, PathOp.INTERSECTION)
def tf(p, a=1, b=0, c=0, d=1, e=0, f=0):
    r = Path(); p.draw(TransformPen(r.getPen(), (a,b,c,d,e,f))); return r
def mv(p, x, y=0): return tf(p, e=x, f=y)
def flip(p, w, h): return tf(p, -1, 0, 0, -1, w, h)           # rotate 180 inside w x h
def band(cx, lo, hi, x0=-BIG, x1=BIG, t=T):                   # leaning strip; lo/hi are heights at cx
    return poly((x0,lo+(x0-cx)*t),(x1,lo+(x1-cx)*t),(x1,hi+(x1-cx)*t),(x0,hi+(x0-cx)*t))
def diag(xb, yb, xt, yt, th):                                 # stroke, cut flat top and bottom
    w = th*math.hypot(1, (xt-xb)/(yt-yb))/2
    return poly((xb-w,yb),(xb+w,yb),(xt+w,yt),(xt-w,yt))

def eight(W, h0, h1, S, H, t, inset, lp=.5, ext=None):
    """Two stacked zeros pinched at the waist, parted by one leaning bar."""
    m = h0+(h1-h0)*.53; c = W/2; lap = H*lp
    top, bot = rr(inset,m-lap,W-inset,h1,BIG), rr(0,h0,W,m+lap,BIG)
    ct, cb = rr(inset+S,m-BIG,W-inset-S,h1-H,BIG,(h1-m)*.42), rr(S,h0+H,W-S,m+BIG,BIG,(m-h0)*.42)
    if ext is not None:                                       # light weights: round the counters so the waist can go deep
        ct, cb = rr(inset+S,m-ext,W-inset-S,h1-H,BIG), rr(S,h0+H,W-S,m+ext,BIG)
    bar = band(c, m-H*.5, m+H*.5, t=t)
    return D(U(top, bot), D(I(ct, band(c, m+H*.5, BIG, t=t)), rect(-BIG,-BIG,-BIG+1,-BIG+1)), I(cb, band(c, -BIG, m-H*.5, t=t)))

def draw(S):
    """All glyphs for stem weight S -> {name: (path, lsb, rsb)}"""
    k = (S-84)/(146-84)                    # 0 regular, 1 bold
    H = S*(.92-.06*k); w = lambda a, b: a+(b-a)*k
    G = {}; R, N, V = w(46,30), w(78,56), w(16,8)     # side bearings: round, straight, diagonal
    def ring(x0, y0, x1, y1, r=BIG, s=S, h=H):
        r = min(r, (x1-x0)/2, (y1-y0)/2)
        return D(rr(x0,y0,x1,y1,r), rr(x0+s,y0+h,x1-s,y1-h, r-s*.97, r-h*.97))
    def add(n, p, l, r): G[n] = (p, l, r)
    def arch(x0, x1, top, bot=0): return I(ring(x0,bot-900,x1,top), rect(-BIG,bot,BIG,BIG))
    def bowl(x0, x1, bot, top): return I(ring(x0,bot,x1,top+900), rect(-BIG,-BIG,BIG,top))
    st = lambda x, y0, y1: rect(x, y0, x+S, y1)
    hb = lambda x0, x1, y: rect(x0, y-H/2, x1, y+H/2)

    # ----- lowercase -----
    lw = w(470, 520); o = ring(0,-OV,lw,XH+OV); nw = w(430,486)
    add('o', o, R, R)
    add('b', U(o, st(0,0,ASC)), N, R); add('d', U(o, st(lw-S,0,ASC)), R, N)
    add('p', U(o, st(0,DESC,XH)), N, R); add('q', U(o, st(lw-S,DESC,XH)), R, N)
    add('a', U(o, st(lw-S,0,XH)), R, N)
    hook = I(ring(0,DESC-OV,lw,XH), rect(-BIG,-BIG,BIG,20)); hook = D(hook, band(lw*.5,-60,BIG,-BIG,lw*.5))
    add('g', U(o, st(lw-S,0,XH), hook), R, N)
    gap = w(96,70)
    add('c', D(o, band(lw/2, XH/2-gap-lw*.18, XH/2+gap-lw*.18, lw/2)), R, w(24,10))
    ec = XH/2+w(6,12); e = D(o, band(lw/2, ec-H*.45-w(104,76), ec-H*.45, lw/2))
    add('e', U(e, I(band(lw/2, ec-H*.45, ec+H*.45), rr(0,-OV,lw,XH+OV,BIG))), R, R)
    add('n', U(arch(0,nw,XH+OV), st(0,0,XH)), N, N-6); add('h', U(arch(0,nw,XH+OV), st(0,0,ASC)), N, N-6)
    u = U(bowl(0,nw,-OV,XH), st(nw-S,0,XH)); add('u', u, N-6, N)
    mw = w(390,452); add('m', U(arch(0,mw,XH+OV), mv(arch(0,mw,XH+OV), mw-S), st(0,0,XH)), N, N-6)
    rw = w(300,316); add('r', U(st(0,0,XH), rect(0,XH-H*.5,nw/2,XH), I(arch(0,nw,XH), rect(-BIG,XH-H*2.2,rw,BIG))), N, V)
    add('i', U(st(0,0,XH), rr(-w(10,8),XH+w(74,54),S+w(10,8),XH+w(74,54)+S+w(20,16),BIG)), N, N)
    jw = w(230,280); jh = D(I(ring(0,DESC-OV,2*jw,XH+900), rect(-BIG,-BIG,BIG,0)), rect(jw,-BIG,BIG,BIG))
    jb = tf(jh, -1, 0, 0, 1, jw, 0); jb = D(jb, band(0,DESC+H*1.25,BIG,-BIG,jw-S)); dot = rr(-w(10,8),XH+w(74,54),S+w(10,8),XH+w(74,54)+S+w(20,16),BIG)
    add('dotlessj', U(jb, st(jw-S,-5,XH)), -w(70,80), N); add('j', U(jb, st(jw-S,-5,XH), mv(dot,jw-S)), -w(70,80), N)
    add('dotlessi', st(0,0,XH), N, N); add('l', st(0,0,ASC), N, N)
    fw = w(250,300); ff = I(ring(0,-900,2*fw,ASC+OV), rect(-BIG,0,fw,BIG))
    add('f', U(ff, rect(-w(74,62),XH-H,fw-10,XH)), V+6, V)
    tt = I(ring(0,-OV,2*fw,1600), rect(-BIG,-BIG,fw,XH+w(140,130)))
    add('t', U(tt, rect(-w(74,62),XH-H,fw-6,XH)), V+6, w(24,16))
    def kay(W, h, top, ya, f):                                # arm leaves the stem at ya; leg leaves the arm at fraction f
        xt = W-S*.66; g = (h-ya)/(xt-S); far = (S-900, ya-900*g)
        arm = I(diag(*far, xt, h, S*.97), rect(S*.5,0,BIG,h)); lx = S+(xt-S)*f; ly = ya+(h-ya)*f; bx = W-S*.6
        q = (ly)/(bx-lx); leg = diag(bx, 0, lx-300, ly+300*q, S); under = poly(far, (S+2000, ya+2000*g), (S+2000,-BIG), (far[0],-BIG))
        return U(st(0,0,top), arm, I(leg, under))
    add('k', kay(w(400,490),XH,ASC,w(190,170),w(.2,.22)), N, V)
    def vee(W, h, th): return U(diag(W/2,0,th*.56,h,th), diag(W/2,0,W-th*.56,h,th))
    add('v', vee(w(450,530),XH,S*.96), V, V)
    def dub(W, h, th): return U(vee(W,h,th), mv(vee(W,h,th), W-2*th*.56))
    add('w', dub(w(370,440),XH,S*.88), V, V)
    xw = w(440,530); add('x', U(diag(S*.62,0,xw-S*.62,XH,S*.96), diag(xw-S*.62,0,S*.62,XH,S*.96)), V, V)
    add('y', U(u, D(I(ring(0,DESC-OV,nw,XH), rect(-BIG,-BIG,BIG,20)), band(nw*.5,-60,BIG,-BIG,nw*.5)), st(nw-S,0,XH)), N-6, N)
    def zed(W, h): 
        d = diag(S*.64,H*.0,W-S*.64,h,S*1.0)
        return U(rect(0,0,W,H), rect(0,h-H,W,h), I(d, rect(0,0,W,h)))
    add('z', zed(w(400,460),XH), w(36,24), w(36,24))
    def ess(W, h, up=.53):
        m = h*up; t = ring(w(10,8),m-H/2,W-w(8,6),h+OV); b = ring(0,-OV,W,m+H/2); c = W/2
        ty, by = (m-H/2+h+OV)/2, (m+H/2-OV)/2
        t = D(t, band(W, -BIG, ty+w(34,26), c)); b = D(b, band(0, by-w(34,26), BIG, -BIG, c))
        return U(t, b)
    add('s', ess(w(390,460),XH), w(34,22), w(34,22))

    # ----- capitals -----
    cw = w(620,660); O = ring(0,-OV,cw,CAP+OV); cg = w(112,80)
    add('O', O, R, R)
    add('C', D(O, band(cw/2, CAP/2-cg-cw*.18, CAP/2+cg-cw*.18, cw/2)), R, w(28,14))
    g = D(O, band(cw/2, CAP/2-H*.3, CAP/2+cg+w(10,10)-cw*.1, cw/2))
    g = U(D(O, band(cw/2, CAP/2-BIG*0-H/2, CAP/2+cg*1.1-cw*.06, cw/2)), I(rect(cw*.52,CAP/2-H+w(6,4),cw,CAP/2+w(6,4)), rr(0,-OV,cw,CAP+OV,BIG)))
    g = D(g, I(band(cw/2, CAP/2+w(6,4)-cw*0, CAP/2+cg*1.1-cw*.06, cw/2), rect(cw/2,CAP/2+w(6,4),BIG,BIG))); add('G', g, R, R)
    add('Q', U(O, diag(cw-S*.5,-OV-w(10,0),cw*.56,CAP*.32,S*.95)), R, V)
    add('I', st(0,0,CAP), N, N); add('L', U(st(0,0,CAP), rect(0,0,w(400,440),H)), N, V+6)
    ew = w(430,470); E = U(st(0,0,CAP), rect(0,CAP-H,ew,CAP), hb(0,ew-w(36,30),CAP/2+w(10,8)))
    add('E', U(E, rect(0,0,ew,H)), N, w(34,22)); add('F', U(st(0,0,CAP), rect(0,CAP-H,ew,CAP), hb(0,ew-w(40,34),CAP/2-w(6,4))), N, V)
    Hw = w(560,610); add('H', U(st(0,0,CAP), st(Hw-S,0,CAP), hb(0,Hw,CAP/2+w(6,4))), N, N)
    def dee(W, y0, y1, r=BIG):                                # flat left, round right
        return I(ring(-2000,y0,W,y1,r), rect(0,-BIG,BIG,BIG))
    add('D', U(st(0,0,CAP), dee(w(580,620),0,CAP,w(290,310))), N, R)
    pw = w(490,540); pm = w(300,282); add('P', U(st(0,0,CAP), dee(pw,pm-H/2,CAP)), N, w(28,16))
    add('R', U(st(0,0,CAP), dee(pw,pm-H/2+20,CAP), diag(pw-S*.48,0,pw*.5,pm+30,S)), N, V)
    bm = CAP*.525; add('B', U(st(0,0,CAP), dee(w(480,530),bm-H/2,CAP), dee(w(520,568),0,bm+H/2)), N, R-4)
    Jw = w(400,450); J = I(ring(0,-OV,Jw,1900), rect(-BIG,-BIG,BIG,CAP)); add('J', D(J, band(0,CAP*.3,BIG,-BIG,Jw-S)), w(28,18), N)
    Uw = w(560,604); add('U', bowl(0,Uw,-OV,CAP), N-4, N-4)
    add('T', U(rect(0,CAP-H,w(520,570),CAP), st(w(260,285)-S/2,0,CAP)), V+8, V+8)
    add('S', ess(w(500,560),CAP), w(38,26), w(38,26)); add('Z', zed(w(510,560),CAP), w(36,24), w(36,24))
    add('V', vee(w(610,690),CAP,S*.98), V, V); add('W', dub(w(480,560),CAP,S*.9), V, V)
    aw = w(620,700); A = flip(vee(aw,CAP,S*.98), aw, CAP); inner = poly((S*.5,0),(aw-S*.5,0),(aw/2,CAP)); add('A', U(A, I(rect(0,w(160,128),aw,w(160,128)+H*.95), inner)), V, V)
    add('X', U(diag(S*.62,0,w(590,670)-S*.62,CAP,S*.98), diag(w(590,670)-S*.62,0,S*.62,CAP,S*.98)), V, V)
    yw = w(570,650); ym = w(290,270); add('Y', U(st(yw/2-S/2,0,ym+30), mv(vee(yw,CAP-ym,S*.98),0,ym)), V, V)
    add('K', kay(w(550,640),CAP,CAP,w(250,220),w(.2,.2)), N, V)
    add('M', U(st(0,0,CAP), st(w(680,760)-S,0,CAP), I(U(diag(w(340,380),w(130,110),S*.55,CAP,S*.9), diag(w(340,380),w(130,110),w(680,760)-S*.55,CAP,S*.9)), rect(0,0,w(680,760),CAP))), N, N)
    nW = w(580,640); add('N', U(st(0,0,CAP), st(nW-S,0,CAP), I(diag(nW-S*.6,0,S*.6,CAP,S), rect(0,0,nW,CAP))), N, N)

    # ----- figures (tabular: all share one advance) -----
    fwid = w(480,520); z = ring(0,-OV,fwid,CAP+OV); solid = rr(0,-OV,fwid,CAP+OV,BIG)
    F = {}; F['zero'] = z
    F['eight'] = eight(fwid, -OV, CAP+OV, S, H, T*w(.62,1), w(30,16), .55, None if k > .5 else S*.12)
    F['one'] = U(st(w(190,196),0,CAP), I(band(w(190,196)+S, CAP-H*1.08, CAP, w(40,26), w(190,196)+S*.6), rect(-BIG,0,BIG,CAP)))
    top = I(ring(0,CAP-w(400,420),fwid,CAP+OV), band(0,CAP-w(210,215),BIG,-BIG,BIG, 0))
    t2 = D(ring(0,CAP+OV-fwid,fwid,CAP+OV), rect(-BIG,-BIG,BIG,CAP+OV-fwid/2))
    yy = CAP+OV-fwid/2
    dg = poly((fwid,yy+1),(fwid-S,yy+1),(0,H),(0,0),(S*1.25,0),(fwid,yy-w(60,70)))
    leg = Path(); q = leg.getPen(); q.moveTo((fwid,yy+1)); q.curveTo((fwid,yy-w(95,100)),(fwid-w(40,40),yy-w(150,150)),(fwid-w(100,104),yy-w(215,205)))
    q.lineTo((S*.9+w(40,46),0)); q.lineTo((0,0)); q.lineTo((0,H*.9)); q.lineTo((fwid-S-w(70,52),yy-w(150,122))); q.curveTo((fwid-S-w(22,16),yy-w(95,76)),(fwid-S,yy-w(60,50)),(fwid-S,yy+1)); q.closePath()
    t2 = D(t2, rect(-BIG,-BIG,fwid*.4,yy+w(26,18)))
    F['two'] = U(t2, leg, rect(0,0,fwid,H))

    m = CAP*.53; cut = lambda p, *b: D(p, *b)
    t3 = cut(ring(w(14,10),m-H/2,fwid-w(14,10),CAP+OV), band(0,-BIG,(m-H/2+CAP+OV)/2+w(40,30),-BIG,fwid*.5,-T)); b3 = cut(ring(0,-OV,fwid,m+H/2), band(0,(m+H/2-OV)/2-w(40,30),BIG,-BIG,fwid*.5,T))
    F['three'] = U(t3, b3, hb(fwid*.34,fwid*.55,m))
    F['four'] = U(st(w(310,310),0,CAP), rect(0,w(140,118),fwid+w(20,26),w(140,118)+H), I(diag(S*.45,w(140,118),w(310,310)+S*.35,CAP,S), rect(0,0,w(310,310)+S,CAP)))
    fb = w(450,460); b5 = cut(ring(0,-OV,fwid,fb), band(0,(fb-OV)/2-w(60,46),BIG,-BIG,fwid*.45,T))
    F['five'] = U(b5, hb(w(30,24),fwid*.5,fb-H/2), rect(w(30,24),fb-H,w(30,24)+S*.94,CAP), rect(w(30,24),CAP-H,fwid-w(30,24),CAP))
    sb = w(430,446); six = U(cut(z, band(fwid, -BIG, CAP-w(196,190), fwid*.5)), ring(0,-OV,fwid,sb)); F['six'] = six; F['nine'] = flip(six, fwid, CAP)
    F['seven'] = U(rect(0,CAP-H,fwid,CAP), I(diag(w(140,140),0,fwid-S*.56,CAP,S), rect(0,0,fwid,CAP)))
    adv = fwid+2*w(44,28)
    for n, p in F.items():
        b = p.bounds; l = (adv-(b[2]-b[0]))/2; add(n, p, l, l)

    # ----- punctuation and symbols -----
    d = S*1.12; dt = rr(0,0,d,d,BIG); com = U(dt, poly((d*.36,d*.5),(d,d*.5),(d*.55,-d*.62),(d*.02,-d*.62)))
    com = U(dt, diag(d*.28,-d*.6,d*.7,d*.5,d*.55)); P = w(52,40)
    add('period', dt, P, P); add('comma', com, P, P); add('colon', U(dt, mv(dt,0,XH-d)), P, P); add('semicolon', U(com, mv(dt,0,XH-d)), P, P)
    add('ellipsis', U(dt, mv(dt,d*1.75), mv(dt,d*3.5)), P, P); add('periodcentered', mv(dt,0,CAP/2-d/2), P, P); add('bullet', rr(0,CAP/2-d*.85,d*1.7,CAP/2+d*.85,BIG), P, P)
    ex = U(dt, poly((d/2-S*.4,d+w(64,46)),(d/2+S*.4,d+w(64,46)),(d/2+S*.54,CAP),(d/2-S*.54,CAP))); add('exclam', ex, P+8, P+8); add('exclamdown', flip(ex,d,XH), P+8, P+8)
    Wq = w(420,480); qr = Wq/2; qt = D(ring(0,CAP+OV-Wq,Wq,CAP+OV), rect(-BIG,-BIG,Wq/2,CAP+OV-Wq/2+20)); qs = U(qt, rect(Wq/2-S/2,d+w(64,46),Wq/2+S/2,CAP+OV-Wq+H), mv(dt,Wq/2-d/2))
    add('question', qs, w(28,18), w(36,26)); add('questiondown', flip(qs,Wq,XH), w(36,26), w(28,18))
    tick = diag(S*.3,CAP-w(210,230),S*.78,CAP,S*.9); tickr = tf(tick,-1); dx = S*1.55
    tickr = flip(tick, S, 2*CAP-w(210,230))
    add('quoteright', tick, P, P); add('quoteleft', tf(tick,-1,0,0,1,S,0), P, P); add('quotedblright', U(tick, mv(tick,dx)), P, P)
    a = tf(tick,-1,0,0,1,S,0); add('quotedblleft', U(a, mv(a,dx)), P, P); low = mv(tick,0,d-CAP); add('quotesinglbase', low, P, P); add('quotedblbase', U(low, mv(low,dx)), P, P)
    a = rect(0,CAP-w(220,240),S*.92,CAP); add('quotesingle', a, P, P); add('quotedbl', U(a, mv(a,dx)), P, P)
    hy = w(250,270); y = w(250,256)
    for n, l in (('hyphen',hy),('endash',500),('emdash',900)): add(n, hb(0,l,y+H/2), w(50,40), w(50,40))
    add('uni00AD', hb(0,hy,y+H/2), w(50,40), w(50,40)); add('underscore', rect(0,-140,500,-140+H*.8), 0, 0)
    sl = lambda x: diag(S*.5,-90,w(340,400),CAP+60,S*.9); add('slash', sl(0), 14, 14); b = sl(0).bounds; add('backslash', tf(sl(0),-1,0,0,1,0,0), 14, 14)
    add('bar', rect(0,-160,S*.86,CAP+100), N, N)
    br = D(ring(0,-150,w(520,580),CAP+70), rect(w(220,250),-BIG,BIG,BIG)); add('parenleft', br, w(48,36), w(30,26)); add('parenright', tf(br,-1), w(30,26), w(48,36))
    bw = w(220,260); bk = U(rect(0,-150,S*.94,CAP+70), rect(0,-150,bw,-150+H*.9), rect(0,CAP+70-H*.9,bw,CAP+70)); add('bracketleft', bk, N, w(24,16)); add('bracketright', tf(bk,-1), w(24,16), N)
    c = CAP/2-40; x0 = w(74,70); cu = U(I(ring(x0,-150,x0+900,CAP+70,w(130,160)), rect(-BIG,-BIG,x0+w(190,220),BIG)), rect(0,c-H*.45,x0+S*.5,c+H*.45)); add('braceleft', cu, w(24,16), w(24,16)); add('braceright', tf(cu,-1), w(24,16), w(24,16))
    mW = w(440,480); mc = w(300,305); m9 = S*.9; plus = U(hb(0,mW,mc), rect(mW/2-m9/2,mc-mW/2,mW/2+m9/2,mc+mW/2)); gp = w(86,104)
    M = w(46,36); add('plus', plus, M, M); add('minus', hb(0,mW,mc), M, M); add('equal', U(hb(0,mW,mc+gp), hb(0,mW,mc-gp)), M, M)
    add('plusminus', U(mv(plus,0,50), hb(0,mW,H/2-10)), M, M); r2 = math.sqrt(.5); add('multiply', tf(tf(plus,1,0,0,1,-mW/2,-mc), r2, r2, -r2, r2, 0, mc), M, M)
    add('divide', U(hb(0,mW,mc), mv(dt,mW/2-d/2,mc+H/2+w(54,34)), mv(dt,mW/2-d/2,mc-H/2-w(54,34)-d)), M, M)
    vh = mW*.5; chev = lambda X, h, th: U(poly((0,mc-th/2),(0,mc+th/2),(X,mc+h+th/2),(X,mc+h-th/2)), poly((0,mc-th/2),(0,mc+th/2),(X,mc-h+th/2),(X,mc-h-th/2)))
    add('less', chev(mW,vh*.72,S*1.08), M, M); add('greater', tf(chev(mW,vh*.72,S*1.08),-1), M, M)
    gu = lambda: chev(w(170,190),w(150,165),S*1.25); gg = U(gu(), mv(gu(),S*1.9)); gy = -40
    add('guilsinglleft', mv(gu(),0,gy), M, M); add('guilsinglright', mv(tf(gu(),-1),0,gy), M, M); add('guillemotleft', mv(gg,0,gy), M, M); add('guillemotright', mv(tf(gg,-1),0,gy), M, M)
    hs = w(560,640); sh = U(*[diag(x,0,x+120,CAP,S*.84) for x in (w(150,170),w(350,400))], hb(w(10,10),hs,CAP*.68), hb(-w(20,20),hs-w(30,30),CAP*.32)); add('numbersign', sh, 24, 24)
    add('asterisk', mv(U(*[tf(rect(-S*.36,-w(140,160),S*.36,w(140,160)), math.cos(a), math.sin(a), -math.sin(a), math.cos(a)) for a in (0, math.pi/3, 2*math.pi/3)]),0,CAP-w(140,160)), 30, 30)
    small = ring(0,0,w(270,310),w(330,350),BIG,S*.8,H*.8); pc = U(mv(small,0,CAP-w(330,350)+OV), mv(small,w(430,500),-OV), diag(w(170,190),0,w(530,620),CAP,S*.76)); add('percent', pc, R, R)
    add('degree', ring(0,CAP-w(250,290),w(250,290),CAP+OV,BIG,S*.78,H*.78), 36, 36)
    s8 = ess(w(480,530),CAP); add('dollar', U(s8, rect(w(240,265)-S*.38,CAP-10,w(240,265)+S*.38,CAP+100), rect(w(240,265)-S*.38,-100,w(240,265)+S*.38,10)), w(38,26), w(38,26))
    add('cent', U(G['c'][0], rect(lw/2-S*.38,XH-10,lw/2+S*.38,XH+110), rect(lw/2-S*.38,-110,lw/2+S*.38,10)), R, w(24,10))
    eu = D(ring(0,-OV,w(560,600),CAP+OV), rect(w(450,440),-BIG,BIG,BIG)); h8 = H*.72; add('Euro', U(eu, rect(-w(70,60),CAP/2+w(22,12),w(360,370),CAP/2+w(22,12)+h8), rect(-w(70,60),CAP/2-w(22,12)-h8,w(330,340),CAP/2-w(22,12))), 24, 20)
    lb = D(ring(w(70,60),0-900,w(70,60)+w(390,430),CAP+OV), rect(-BIG,-BIG,BIG,0), rect(w(70,60)+S+4,-BIG,BIG,CAP-w(215,220))); add('sterling', U(lb, rect(0,0,w(460,510),H), rect(0,CAP*.4,w(360,390),CAP*.4+H*.9)), 28, 28)
    add('yen', U(G['Y'][0], hb(w(80,70),yw-w(80,70),w(265,290)), hb(w(80,70),yw-w(80,70),w(120,118))), V, V)
    aW = w(500,560); a = D(ring(0,-OV,aW,w(420,425)), rect(aW*.5,w(200,206),BIG,BIG))
    amp = U(a, ring(w(60,50),w(420,425)-H,w(430,490),CAP+OV)); add('ampersand', U(amp, rect(aW*.42,w(200,206),aW+w(90,80),w(200,206)+H)), R, V)
    aT = w(760,840); at = D(ring(0,-130,aT,CAP+30,BIG,S*.72,H*.72), rect(aT*.62,-BIG,BIG,w(230,240))); io = ring(aT*.27,w(110,112),aT*.27+w(330,370),w(460,470),BIG,S*.78,H*.78); ax = aT*.27+w(330,370)
    add('at', U(at, io, rect(ax-S*.78,w(110,112),ax,w(460,470)), I(ring(ax-S*.78,w(90,92),aT,BIG,BIG,S*.72,H*.72), rect(-BIG,-BIG,BIG,w(240,250)))), R, R)
    add('asciicircum', mv(tf(vee(w(400,460),w(270,290),S*.9),1,0,0,-1,0,0),0,CAP), 30, 30)
    add('asciitilde', I(U(*[mv(p,0,mc-w(90,105)) for p in (D(ring(0,-BIG,w(250,280),w(180,200)+0), rect(-BIG,-BIG,BIG,w(60,64))), D(ring(w(250,280)-S,0,2*w(250,280)-S,BIG), rect(-BIG,w(120,140),BIG,BIG)))]), rect(-BIG,-BIG,BIG,BIG)), M, M)
    cr = ring(0,-OV,w(720,740),CAP+OV,BIG,S*.56,H*.56)
    def mini(n, s, cx, cy):
        p = G[n][0]; b = p.bounds; return tf(p, s, 0, 0, s, cx-s*(b[0]+b[2])/2, cy-s*(b[1]+b[3])/2)
    add('copyright', U(cr, mini('C',.52,w(360,370),CAP/2)), R, R); add('registered', U(cr, mini('R',.48,w(370,380),CAP/2)), R, R)
    add('trademark', U(mini('T',.5,130,CAP-175), mini('M',.5,w(440,500),CAP-175)), 30, 30)

    # ----- accents -----
    L = S*.82; acc = {}
    acc['acute'] = diag(0,0,w(80,80),w(130,140),L); acc['grave'] = tf(acc['acute'],-1)
    acc['circumflex'] = tf(vee(w(270,320),w(130,140),L),1,0,0,-1,0,w(130,140)); acc['caron'] = vee(w(270,320),w(130,140),L)
    dd = rr(0,0,S*1.02,S*1.02,BIG); acc['dieresis'] = U(dd, mv(dd,S*1.02+w(70,46))); acc['dotaccent'] = dd; acc['ring'] = ring(0,-20,w(190,220),w(170,200),BIG,S*.62,H*.62)
    acc['macron'] = rect(0,20,w(250,280),20+H*.8); q1, q2 = w(160,180), S*.7
    acc['tilde'] = U(D(ring(0,-BIG,q1,w(130,150),BIG,q2,H*.72), rect(-BIG,-BIG,BIG,w(30,30))), D(ring(q1-q2,0,2*q1-q2,BIG,BIG,q2,H*.72), rect(-BIG,w(100,120),BIG,BIG)))
    acc['breve'] = I(ring(0,0,w(250,290),BIG,BIG,S*.72,H*.76), rect(-BIG,-BIG,BIG,w(120,130)))
    ced = U(rect(-S*.36,-70,S*.36,20), diag(-S*.5,DESC,S*.1,-50,S*.8))
    for m9, s in {'grave':'AEIOUaeiouNn','acute':'AEIOUYaeiouyCcNnSsZzLlRr','circumflex':'AEIOUaeiouCcGgHhJjSsWwYy','tilde':'ANOanoIiUu','dieresis':'AEIOUYaeiouyWw','ring':'AaUu','caron':'CcDEeNnRrSsZzTGg','macron':'AEIOUaeiou','breve':'AaGgUu','dotaccent':'CcEeGgIZz'}.items():
        for ch in s:
            bn = {'i':'dotlessi','j':'dotlessj'}.get(ch, ch); p, l, r = G[bn]; b = p.bounds; a = acc[m9]; ab = a.bounds
            cx = (b[0]+b[2])/2 if ch != 'L' else b[0]+S/2 + 40
            if ch in 'j': cx = b[2]-S/2
            y0 = max(CAP if ch.isupper() else XH, b[3] if ch in 'hl' else 0) + w(66,46)
            G[ch+m9] = (U(p, mv(a, cx-(ab[0]+ab[2])/2, y0-ab[1])), l, r, p)
    for ch in 'CcSs':
        p, l, r = G[ch]; b = p.bounds; G[ch+'cedilla'] = (U(p, mv(ced,(b[0]+b[2])/2)), l, r, p)
    for ch, W, h in (('O',cw,CAP),('o',lw,XH)):
        G[ch+'slash'] = (U(G[ch][0], diag(W*.08,-OV-36,W*.92,h+OV+36,S*.7)), R, R, G[ch][0])
    p = G['D'][0]; G['Eth'] = G['Dcroat'] = (U(p, hb(-w(70,54),w(260,290),CAP/2)), 14, R); G['dcroat'] = (U(G['d'][0], rect(lw*.5,ASC-w(150,140),lw+w(60,50),ASC-w(150,140)+H*.72)), R, 8)
    G['eth'] = (U(ring(0,-OV,lw,w(470,480)), I(ring(-200,-900,lw,ASC,w(330,350)), rect(lw*.42,XH/2,BIG,BIG)), rect(lw*.3,ASC-w(150,160),lw+20,ASC-w(150,160)+H*.66)), R, R)
    G['Thorn'] = (U(st(0,0,CAP), dee(pw,CAP*.2-H/2+10,CAP*.84)), N, w(28,16)); G['thorn'] = (U(o, st(0,DESC,ASC)), N, R)
    G['Lslash'] = (U(G['L'][0], band(S/2,CAP*.42,CAP*.42+H*.9,-w(70,56),S+w(110,90))), 14, V); G['lslash'] = (U(G['l'][0], band(S/2,CAP*.48,CAP*.48+H*.8,-w(70,50),S+w(70,50))), 14, 14)
    G['AE'] = (U(I(A, rect(-BIG,0,aw/2+S*.3,CAP)), rect(aw*.24,w(160,128),aw/2+40,w(160,128)+H*.95), mv(G['E'][0],aw/2-10)), V, w(34,22)); G['OE'] = (U(I(O, rect(0,-BIG,cw/2+S,BIG)), mv(G['E'][0],cw/2+10)), R, w(34,22))
    G['ae'] = (U(o, mv(G['e'][0],lw-S)), R, R); G['oe'] = (U(o, mv(G['e'][0],lw-S)), R, R)
    gs = U(st(0,0,XH), I(ring(0,-BIG,w(400,450),ASC+OV), rect(-BIG,XH-60,BIG,BIG)), I(dee(w(400,450),w(400,410)-H/2,ASC+OV), rect(w(190,210),-BIG,BIG,BIG)), dee(w(440,500),-OV,w(400,410)+H/2)); gs = D(gs, rect(S,-BIG,w(190,210),w(400,410)-H/2)); G['germandbls'] = (D(gs, rect(S,H*0+w(400,410)-H/2,w(160,180),w(400,410)+H/2)), N, R)

    out = {}
    for n, v in G.items():
        p = v[0]; ref = (v[3] if len(v) > 3 else p).bounds
        out[n] = (mv(p, v[1]-ref[0]), round(ref[2]-ref[0]+v[1]+v[2]))
    out['space'] = (Path(), round(w(230,210))); out['uni00A0'] = out['space']
    out['.notdef'] = (ring(0,0,420,CAP,1,60,60), 480)
    return out

from fontTools import agl
def cmap(G):
    c = {}
    for n in G:
        if n == '.notdef': continue
        u = agl.toUnicode(n)
        if len(u) == 1: c[ord(u)] = n
    c[0x2212] = 'minus'; return c

FEA = """languagesystem DFLT dflt; languagesystem latn dflt;
@rl=[o e c d q g a %s]; @v=[v w y]; @A=[A %s]; @O=[O C G Q %s];
feature kern {
 pos @A [T V W Y] -62; pos [T V W Y] @A -62; pos [T Y] @rl -72; pos [V W] @rl -36; pos [T Y] [s z u n m r p] -48;
 pos [P F] @A -60; pos [P F T V W Y r v w f] [period comma ellipsis] -74; pos L [T V W Y] -66; pos L [quoteright quotesingle quotedbl quotedblright] -70;
 pos @A [quoteright quoteleft quotesingle quotedbl] -50; pos @A [v w] -20; pos @A @O -14; pos @O @A -12; pos [v w k x] @rl -14; pos @rl [v w x] -12;
 pos r @rl -14; pos [k K X] [o e c d q g] -18; pos z o -6;
} kern;"""

def build(style, S):
    G = draw(S); fam = 'Zero8'; order = ['.notdef', 'space'] + sorted(g for g in G if g not in ('.notdef','space'))
    os.makedirs(f'{OUT}/fonts', exist_ok=True); bold = style == 'Bold'
    for ttf in (True, False):
        fb = FontBuilder(1000, isTTF=ttf); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap(G)); gl, met = {}, {}
        for n in order:
            p, adv = G[n]; p = Path(p); p.simplify(fix_winding=True, clockwise=ttf)
            if ttf:
                t = TTGlyphPen(None); p.draw(Cu2QuPen(t, .6)); gl[n] = t.glyph()
            else:
                t = T2CharStringPen(adv, None); r = DecomposingRecordingPen({}); p.draw(r)
                from fontTools.pens.qu2cuPen import Qu2CuPen
                p.draw(Qu2CuPen(t, .5, all_cubic=True)); gl[n] = t.getCharString()
            met[n] = (adv, round(p.bounds[0]) if n not in ('space','uni00A0') else 0)
        if ttf: fb.setupGlyf(gl)
        else: fb.setupCFF(f'{fam}-{style}', {'FullName': f'{fam} {style}', 'FamilyName': fam, 'Weight': style}, gl, {})
        fb.setupHorizontalMetrics(met); fb.setupHorizontalHeader(ascent=950, descent=-250)
        fb.setupNameTable({'familyName': fam, 'styleName': style, 'uniqueFontIdentifier': f'1.000;{fam}-{style}', 'fullName': f'{fam} {style}', 'psName': f'{fam}-{style}', 'version': 'Version 1.000'})
        fb.setupOS2(version=4, sTypoAscender=950, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=1000, usWinDescent=260, sxHeight=XH, sCapHeight=CAP, usWeightClass=700 if bold else 400, fsSelection=(1<<5 if bold else 1<<6)|1<<7, achVendID='ZRO8', fsType=0)
        fb.setupPost(underlinePosition=-120, underlineThickness=int(S*.7)); fb.font['head'].macStyle = 1 if bold else 0
        ac = lambda s: ' '.join(n for n in order if len(n) > 2 and n[0] in s and n[1:] in ('grave','acute','circumflex','tilde','dieresis','ring','caron','macron','breve','slash','cedilla','dotaccent'))
        addOpenTypeFeaturesFromString(fb.font, FEA % (ac('oecag'), ac('A'), ac('OCG')))
        fb.save(f'{OUT}/fonts/Zero8-{style}.' + ('ttf' if ttf else 'otf'))
        if ttf:
            f = TTFont(f'{OUT}/fonts/Zero8-{style}.ttf'); f.flavor = 'woff2'; f.save(f'{OUT}/fonts/Zero8-{style}.woff2')
    return G

# ---------- logos ----------
BLUE, INK, WHITE = '#2433FF', '#101014', '#FFFFFF'
def d_of(p, s=1, x=0, y=0):                                   # font units (y up) -> svg (y down)
    q = SVGPathPen(None, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')); p = Path(p); p.simplify(fix_winding=True); p.draw(TransformPen(q, (s,0,0,-s,x,y))); return q.getCommands()
def mark():
    """The symbol, 620 x 800, heavier than the font's 8 so it holds at 16px."""
    W, Hh = 620, 800
    return eight(W, 0, Hh, 168, 138, T, 24), W, Hh
def logos(G):
    os.makedirs(f'{OUT}/logo', exist_ok=True); m, W, Hh = mark(); files = {}
    def svg(n, w, h, body, bg=None, rx=0):
        r = f'<rect width="{w:g}" height="{h:g}" rx="{rx}" fill="{bg}"/>' if bg else ''
        files[n] = (w, h); open(f'{OUT}/logo/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" role="img" aria-label="zero8">{r}{body}</svg>\n')
    x = 0; word = []; prev = None; tight = {'ze':-6,'er':-4,'ro':0,'o8':-8}
    for ch, n in zip('zero8', ('z','e','r','o','eight')):
        p, adv = G[n]; x += tight.get((prev or '')+ch, 0)
        if n == 'eight': x -= 0
        word.append(mv(p, x)); x += adv; prev = ch
    wd = U(*word); b = wd.bounds; ww, wh = b[2]-b[0], b[3]-b[1]
    for c, col in (('blue',BLUE),('black',INK),('white',WHITE)):
        pa = lambda p, *a: f'<path fill="{col}" d="{d_of(p,*a)}"/>'
        svg(f'mark-{c}', W, Hh, pa(m,1,0,Hh)); svg(f'wordmark-{c}', round(ww), round(wh), pa(wd,1,-b[0],b[3]))
        s = wh/Hh
    pa = lambda p, col, *a: f'<path fill="{col}" d="{d_of(p,*a)}"/>'
    s = 620/Hh; icon = lambda col: pa(m, col, s, 512-W*s/2, 512+310)
    svg('icon-blue', 1024, 1024, icon(WHITE), BLUE); svg('icon-white', 1024, 1024, icon(BLUE), WHITE); svg('icon-black', 1024, 1024, icon(WHITE), INK); svg('icon-rounded', 1024, 1024, icon(WHITE), BLUE, 230)
    return files

if __name__ == '__main__':
    build('Regular', 84); G = build('Bold', 146); logos(G)
