"""blender --background --factory-startup --python blender/simgeler.py [-- saat ...]"""
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from mimari import *

def pillar(x,y,z,end,r):
    lathe(ivory,x,y,[(z,r*1.52),(z+.18,r*1.52),(z+.24,r),(end-.31,r*.85),(end-.17,r*1.44),(end-.13,r*1.17),(end,r*1.62)],10)
    for v in [z+.19,end-.29,end-.10]:cyl(trim,x,y,v,1.27*r,.046,10)
def crest(z,r,n):
    for i in range(n):
        with frame(a=tau*i/n):
            lathe(ivory,0,-r,[(z,.108),(z+.09,.109),(z+.19,.051),(z+.24,.095),(z+.36,.007)],6)
def railing(x,y,z,w,h):
    for j in [0,h]:box(ivory,x,y,z+j,w,.11,.075)
    for i in range(round(w/.17)+1):bar(trim,(x-w/2+w*i/round(w/.17),y,z),(x-w/2+w*i/round(w/.17),y,z+h),.029)
def dial(y,z):
    with frame(0,y,z,rx=pi/2):
        for c,r,d in [(trim,.54,0),(ivory,.47,.04),(black,.409,.09),(white,.375,.12)]:cyl(c,0,0,d,r,.055,48)
        for j in range(60):
            with frame(a=tau*j/60):box(black,0,.322,.18,.021 if j%5==0 else .008,.063 if j%5==0 else .028,.012)
        for a,l in [(1.04,.22),(-1.05,.305)]:
            with frame(a=a):box(black,0,l/2,.2,.028,l,.018)
        cyl(brass,0,0,.21,.031,.019)
def tower():
    # 2 * 10.5 * w - w^2 = 81
    width=10.5-sqrt(10.5**2-81)
    for j in range(4):
        w=width-.25*j;d=10.5-.32*j
        box(ivory,0,0,.09+j*.18,w,d,.18)
        for s in [-1,1]:box(ivory,s*(w+d)/4,0,.09+j*.18,(d-w)/2,w,.18)
    cyl(stone,0,0,.72,3.34,4.41,8)
    for i in range(8):
        with frame(a=i*pi/4):
            if i%2==0:
                with frame(0,-3.42):
                    for j in range(8):
                        with frame(a=j*pi/4):
                            pillar(.50,-1.21,.72,3.69,.104)
                            arch(ivory,0,-1.21,3.67,.405,.70,.101,.26,True)
                    for z,r,h in [(4.39,1.44,.22),(4.6,1.51,.16),(4.8,1.38,.09)]:cyl(ivory,0,0,z,r,h,8)
                    dome(0,0,4.88,1.19,.65,stone,16);finial(0,0,5.5,.52)
                    crest(4.85,1.26,16)
                    lathe(ivory,0,-.26,[(.72,.69),(.91,.53),(1.23,.58),(1.36,.7),(1.47,.7),(1.47,.58),(1.32,.52)])
                    cyl(teal,0,-.26,1.39,.57,.018,24)
                    lathe(stone,0,0,[(1.38,.22),(1.55,.14),(2.35,.165),(2.45,.264),(2.52,.22),(2.79,.001)])
                    for j in range(4):
                        with frame(a=j*pi/2):
                            bar(brass,(0,-.12,1.89),(0,-.39,1.89),.047,10)
                            cyl(brass,0,-.39,1.8,.05,.12);cyl(brass,0,-.25,1.91,.02,.105)
                            bar(brass,(-.078,-.25,2.016),(.078,-.25,2.016),.02)
            else:
                window(0,-3.1,.8,1.52,2.55)
                for j in range(-4,5):box(black,j*.16,-3.31,2.23,.022,.04,2.86)
                for j in range(13):box(black,0,-3.32,.9+j*.19,1.5,.031,.018)
            for s in [-1,1]:pillar(1.19*s,-3.09,.72,4.73,.105)
            railing(0,-3.07,5.19,2.55,.39)
    for z,r,h in [(4.78,3.47,.21),(5,3.57,.22),(5.58,3.04,.12),(8.24,3.21,.18),(8.42,3.41,.17),(8.59,3.26,.16)]:
        cyl(ivory,0,0,z,r,h,8)
    cyl(trim,0,0,5.2,1.66,3.3,8)
    for i in range(8):
        with frame(a=i*pi/4):
            for j in range(4):
                x=(j-1.5)*.575
                pillar(x-.287,-2.775,5.32,7.55,.083)
                arch(ivory,x,-2.77,7.55,.228,.47,.084,.31,True)
                box(stone,x,-2.76,8.16,.589,.33,.22)
            railing(0,-2.88,5.27,2.31,.43)
    crest(8.73,2.98,48)
    cyl(stone,0,0,8.7,1.81,8.33,8)
    for i in range(8):
        with frame(a=i*pi/4):
            for s in [-1,1]:
                pillar(.64*s,-1.674,8.76,16.37,.086)
            # Carved lozenge lattice, alternating recessed and raised courses
            for j in range(21):
                for k in range(3):
                    with frame((k-1)*.335,-1.68,9.02+j*.331,ry=pi/4):
                        box(ivory,0,0,0,.208,.07,.208)
                        box(trim,0,-.042,0,.125,.03,.125)
                        box(stone,0,-.066,0,.073,.037,.073)
            if i%2:
                window(0,-1.74,11.55,.56,1.38);railing(0,-2.02,11.53,.97,.5)
                box(ivory,0,-1.82,11.47,1.09,.56,.16)
            for k in range(5):
                for row in range(3):
                    lathe(ivory,(k-2)*(.31+.038*row),-1.71-row*.128,[(15.98+row*.226,.015),(16.22+row*.226,.209),(16.36+row*.226,.206)],6)
    for z,r,h,c in [(16.72,2.34,.19,ivory),(16.91,2.39,.18,trim),(17.09,2.27,2.64,stone),(19.73,2.42,.27,ivory),(20,2.31,.12,trim)]:
        cyl(c,0,0,z,r,h,8)
    for i in range(8):
        with frame(a=i*pi/4):
            for s in [-1,1]:pillar(.79*s,-2.104,17.09,19.74,.07)
            if i%2:dial(-2.11,18.46)
            else:
                for j in range(3):
                    with frame(0,-2.11,17.61+j*.78,ry=pi/4):
                        box(ivory,0,0,0,.52,.123,.52);box(trim,0,-.074,0,.32,.068,.32)
                        orb(stone,0,-.124,0,.16,.062,.16)
            railing(0,-2.14,20.1,1.79,.41)
            for x in [-.41,.41]:pillar(x,-1.17,20.12,22.31,.079)
            arch(ivory,0,-1.17,22.27,.315,.53,.125,.25,True)
    crest(20.53,2.16,24)
    cyl(dark,0,0,20.15,.42,2.86,8)
    cyl(stone,0,0,22.91,1.48,.32,8)
    crest(23.22,1.31,16)
    dome(0,0,23.2,1.2,.93,stone,16);finial(0,0,24.12,.88)

def minaret(x,y,scale):
    with frame(x,y,scale=scale):
        lathe(stone,0,0,[(0,1.17),(6,1.17),(7.4,.78),(14.62,.73),(15.33,1.17),(15.67,1.22),(15.78,.69),(18.57,.67)],16,False)
        for j in range(15):cyl(trim,0,0,7.6+j*.49,.792-.003*j,.032)
        for j in range(16):
            with frame(a=j*pi/8):
                box(trim,0,-1.17,16.18,.427,.085,.78)
                box(stone,0,-1.224,16.18,.307,.067,.61)
                cyl(ivory,.215,-1.193,15.71,.046,.88,6)
                cyl(ivory,0,-.91,14.86,.06,.53,6,.212)
        cyl(ivory,0,0,16.59,1.28,.098)
        cyl(slate,0,0,18.49,.844,3.28,24,.024);finial(0,0,21.74,.91)
def yali():
    cyl(stone,0,0,0,5.46,7.85,8)
    for j in range(17):cyl(trim,0,0,.15+j*.444,5.47,.032,8)
    for j in range(8):
        with frame(a=j*pi/4):
            box(blue,0,-5.065,3.83,3.18,.09,6.47)
            box(ivory,0,-5.115,3.82,2.98,.06,6.32)
            for s in [-1,1]:
                for k in range(18):
                    with frame(s*1.264,-5.16,.91+.34*k,ry=pi/4):
                        box(blue,0,0,0,.23,.067,.23)
                        box(teal,0,-.04,0,.142,.04,.142)
            window(0,-5.17,.67,1.72,3.69)
            for i in range(7):box(dark,(i-3)*.24,-5.38,2.47,.027,.034,3.59)
            for i in range(10):box(dark,0,-5.38,.88+i*.35,1.73,.04,.028)
            arch(teal,0,-5.194,4.19,1.07,1.68,.092,.13)
            for i in range(7):
                with frame((i-3)*.343,-5.205,6.48,ry=pi/4):box(blue,0,0,0,.22,.12,.22)
    for j in range(4):cyl(wood,0,0,7.36+.124*j,5.49+.112*j,.13,8)
    dome(0,0,7.84,5.01,3.31);finial(0,0,11.14,1.35);minaret(1.02,5.3,1)
def hisar():
    box(stone,0,0,6,33.16,29.42,12)
    for i in range(4):
        with frame(a=i*pi/2):
            d,w=(16.58,29.42) if i%2 else (14.71,33.16)
            for j in range(9):
                x=w*(j-4)/9
                for z in [1.04,7.01]:window(x,-d,z,1.56,2.91)
                if j:box(trim,x-w/18,-d,5.94,.45,.63,11.88)
            for z in [.45,5.78,11.82]:box(ivory,0,-d,z,w+.56,.76,.39)
    for s in [-1,1]:
        for i in [-1,0,1]:
            x,y=s*11.5,i*9.45
            cyl(ivory,x,y,12,4.73,1.45,12);dome(x,y,13.42,4.65,3.86,segments=20);finial(x,y,17.24,.94)
    cyl(stone,0,0,12,9.63,6.52,16)
    for j in range(16):
        with frame(a=tau*j/16):
            window(0,-9.47,14.38,1.24,2.54)
            if j%2==0:box(ivory,1.75,-9.4,14.25,.64,1.2,4.45)
    cyl(ivory,0,0,18.37,9.97,.41,32);dome(0,0,18.72,9.68,7.94);finial(0,0,26.66,1.74)
    minaret(-14,11.7,1.72)

def run(items):
    for name,fn,ang,alt in items:
        if '--' not in sys.argv or name in sys.argv[sys.argv.index('--')+1:]:publish(name,fn,ang,alt)
run([('saat',tower,.44,.18),('yali',yali,.57,.29),('hisar',hisar,-.61,.4)])
def quay(w,d):
    box('A6A19A',0,0,.16,w,d,.55)
    for s in [-1,1]:
        for j in range(2):
            with frame(a=pi*j/2):
                rw,rh=(w,d) if not j else (d,w)
                box(dark,0,s*rh/2,.22,rw,.31,.38)
                for k in range(round(rw/3)):
                    x=-rw/2+1.5+k*3
                    cyl(black,x,s*(rh*.5-.44),.42,.115,.44)
                    cyl(dark,x,s*(rh*.5-.44),.79,.19,.1)
                    with frame(x,s*(rh*.5+.21),.19,rx=pi/2):
                        lathe(black,0,0,[(-.12,.25),(-.12,.42),(-.06,.51),(.075,.51),(.12,.41),(.12,.23),(-.12,.25)],16,True,False)
def pier(konak):
    quay(62.01 if konak else 70.15,29.52 if konak else 11.51)
    if konak:
        copper='4A6B67'
        for x,w,d,h in [(-12,29,22,8.12),(16,27,15.6,5.72)]:
            box(white,x,0,h/2,w,d,h)
            for j in range(4):
                with frame(x,0,a=j*pi/2):
                    l,r=(w,d) if j%2==0 else (d,w)
                    for z in ([2.33,6.06] if h>6 else [2.33]):
                        box(glass,0,-r/2,z,l-.68,.19,3.31 if z<4 else 2.09)
                        for n in range(1,round(l/1.49)):
                            box(white,-l/2+l*n/round(l/1.49),-r/2-.11,z,.126,.21,3.49 if z<4 else 2.18)
                    box(white,0,-r/2-.47,4.26,l+2.22,1.38,.46)
                    if h>6:
                        for n in range(-4,5):box(white,n*1.67,-r/2-1,4.99,.072,.073,1.09)
                        for n in range(4):box(slate,0,-r/2-1,4.62+n*.29,13.64,.05,.043)
            if h>6:
                hip(copper,x,0,h,w+2.33,d+2.3,5.57)
                box(copper,x,0,10.79,12,9.6,4.08)
                hip(copper,x,0,12.86,12.23,9.71,1.05)
            else:hip(copper,x,0,h,w+1,d+1,1.22)
        box(white,-12,-12.25,4.36,7.4,.32,.96);inscription('KONAK',-12,-12.44,4.39,4.9,.64,black)
        return
    ochre='E5B04C'
    box(ochre,14,0,4.44,40,9.74,8.12)
    hip(roof,14,0,8.51,41.27,10.95,1.64)
    for j in range(4):
        with frame(14,0,a=j*pi/2):
            w,d,n=(40,9.74,12) if j%2==0 else (9.74,40,3)
            for z in [.83,4.44,6.87,8.22]:box(ivory,0,-d/2,z,w+.2,.26,.147)
            for i in range(n):
                x=w*((i+.5)/n-.5)
                for z in [1.14,5.19]:
                    window(x,-d/2,z,1.35,2.16,ivory,z<2 and i%4==1)
                if i%3==0:box(ivory,x-1.51,-d/2,4.22,.31,.3,7.93)
                if j%2==0 and i in (1,5,9):
                    box(ivory,x,-d/2-.72,4.53,3.21,1.6,.25)
                    railing(x,-d/2-1.48,4.73,3,1.05)
                    for s in [-1,1]:bar(black,(x+s*1.43,-d/2-1.49,5.76),(x+s*1.43,-d/2,5.76),.044)
    box(ochre,-2.5,0,9.2,5.18,9.83,2.08)
    box(ivory,-2.5,0,10.24,5.72,10.14,.29)
    dome(-2.5,-2.26,10.31,2.66,2.85,'B4AB91',8);finial(-2.5,-2.26,13.11,.97)
    box(blue,-2.5,-4.98,9.27,3.82,.16,.82);inscription('PASAPORT',-2.5,-5.1,9.27,3.38,.46)
    box(glass,-20.51,0,2.35,29.04,6.72,3.9)
    hip(slate,-20.51,0,4.4,29.38,8.78,.82)
    for s in [-1,1]:
        for i in range(18):
            box(white,-34.8+1.68*i,s*3.45,2.34,.14,.21,3.98)
        for z in [1,3.37]:box(white,-20.51,s*3.45,z,29,.16,.127)
def station():
    grey='C3BBAE'
    box(grey,0,3.52,3.59,44,9.22,7.18)
    box(white,0,4.11,9.57,18.67,8.03,7.15)
    for k in range(16):
        for j in range(28):
            x=-21.7+j*1.56+(k%2)*.78
            if abs(x)<21.4:box([grey,'BEB8AF','D3CDC3','C6C1B5'][(j*3+k*k)%4],x,-1.12,.22+k*.42,1.54,.08,.399)
    for i in range(-6,7):
        x=i*3.19;window(x,-1.19,.29,2.13,4.02,'D5CEC1')
        for j in [-1,1]:box(grey,x+j*1.31,-1.28,2.22,.24,.42,4.44)
    for h in [5.96,7.11]:box('A59D8D',0,-1.22,h,44.6,.78,.21)
    hip(roof,0,3.46,7.26,44.44,9.28,.81)
    for x in [-8.66,-5.55,5.55,8.66]:box(grey,x,.04,10.01,.53,.55,6.16)
    for x in [-7.12,7.12]:window(x,-.13,8.68,1.23,3.25,grey,False)
    with frame(0,.06,7.49,rx=pi/2):cyl(glass,0,0,.04,4.24,.23,48)
    arch(grey,0,-.32,7.49,4.32,4.32,.51,.64)
    for k in range(1,19):bar(black,(0,-.36,7.49),(4.31*cos(k*pi/19),-.36,7.49+4.31*sin(k*pi/19)),.054)
    for r in [1.11,2.67,4.1]:arch(black,0,-.37,7.49,r,r,.071,.05)
    box(grey,0,4.11,13.18,19.27,8.5,.32)
    inscription('ALSANCAK GAR',0,-1.67,6.52,8.54,.63,brass)
    inscription('TCDD',0,-.16,13.93,4.13,.91,blue)

run([('pasaport',lambda:pier(False),-.38,.23),('konak',lambda:pier(True),-.74,.31),('gar',station,.38,.17)])
