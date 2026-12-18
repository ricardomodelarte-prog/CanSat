"""Recalcula todas las cifras del manual (unidades SI). Uso: python docs/manual/cuentas.py"""
import math as m, random
g=9.80665; R=287.05; L=0.0065; eps0=8.8542e-12
def sec(t): print("\n== "+t)
def alt(p,p0,t0=288.15): return t0/L*(1-(p/p0)**(R*L/g))
def pres(h,p0=101325,t0=288.15): return p0*(1-L*h/t0)**(g/(R*L))
def rho(p,t,hr=0):
    pv=hr/100*611.2*math_exp(17.62*(t)/(243.12+t)); T=t+273.15
    return (p-pv)/(R*T)+pv/(461.5*T)
math_exp=m.exp
sec("altitud"); print("constante",288.15/L,"exp",R*L/g)
for p in (95400,95460,98000): print(p/100,"hPa ->",round(alt(p,101325),1),"m; con 44330:",round(44330*(1-(p/101325)**.1903),1))
print("dh/dp suelo m/hPa",100/(rho(101325,15)*g)," a 650 m",100/(rho(pres(650),15-.0065*650)*g))
for h in (0,650,750,1150,1650): print(h,"m ISA p=",round(pres(h)/100,1),"hPa rho=",round(rho(pres(h),15-.0065*h),4))
sec("densidad"); print("1013,25/15:",rho(101325,15)," 940/10C",rho(94000,10)," 940/25",rho(94000,25),"humeda 30C 0/100%",rho(101325,30),rho(101325,30,100),1-rho(101325,30,100)/rho(101325,30))
print(" 940hPa 20C 0 vs 60%",rho(94000,20),rho(94000,20,60),100*(1-rho(94000,20,60)/rho(94000,20)))
for base in (0,650):
    for dh in (100,120,500,1000):
        a=rho(pres(base),15-.0065*base); b=rho(pres(base+dh),15-.0065*(base+dh)); print("base",base,"dh",dh,"baja %",round(100*(1-b/a),2))
print("error rho por 1 K %",100/288.15, "por 1 hPa %",100/940)
sec("paracaidas")
def D(M,v,r,cd): A=2*M*g/(r*cd*v*v); return A,2*m.sqrt(A/m.pi)
for M in (.300,.310,.350):
    for v in (8,9,12): print(M,v,"A=%.4f D=%.3f"%D(M,v,1.2,.8))
A,_=D(.35,9,1.2,.8)
for M in (.300,.310,.350): print("con A de .35:",M,"v=",m.sqrt(2*M*g/(1.2*.8*A)))
for r in (1.0,1.1,1.2): print("rho",r,"v=",m.sqrt(2*.31*g/(r*.8*A)))
print("caida libre hasta 9m/s: t",9/g,"h",81/2/g, "Re peso",.31*g)
for h in (100,120,500,1000): print("t caida",h,h/9)
print("50N ->kg",50/g,"; 20 g con .31:",.31*20*g,".35:",.35*20*g," fuerza/peso 50N:",50/(.35*g))
def ciclos(h,on,off,baja,tc,hmin):
    t=(h-baja-9*tc-hmin)/9; return t,t/(on+off)
for h in (100,120,500,1000): print("ciclos",h,"normal",ciclos(h,2,2,10,1,30),"bajo",ciclos(h,.5,.5,5,.5,15))
sec("electricidad"); print("corriente 50uA*1k",50e-6*1e3,"P",(50e-6)**2*1e3)
I=8000/(2e9+1e5); print("divisor I",I,"V baja",I*1e5,"P",8000*I, "por resistencia de 1G V",4000,"P",4000**2/1e9)
print("LSB corriente uA",.256/32768/1e3*1e6,"LSB tension V",2.048/32768*(2e9+1e5)/1e5)
print("limite corriente por fondo uA",256, "divisor entrada HV 12V:",12*22/122)
print("1M con 30uA cae V",30e-6*1e6,"; corto 8kV/1M mA",8000/1e6*1e3)
print("autonomia h",3/.21,"con 90%",.9*3/.21,"4h gastan Ah",.84, "energia Wh",3*3.6)
print("pot EHD 7kV*30uA W",7000*30e-6)
print("elevador: 12V*0.1A =1.2W desde 3.7 al 85%:",1.2/3.7/.85)
print("C: 100uF, 0.1A,1ms dV",.1*1e-3/100e-6)
print("energia C: 1 nF 8 kV J",.5*1e-9*64e6,"tau 1nF*2G s",2e9*1e-9, "8kV->50V en t/tau",m.log(8000/50))
sec("corona")
def peek(r_cm,delta=1,mm=1,gap=12,rc=2.0):
    E=30*mm*delta*(1+.301/m.sqrt(delta*r_cm)); D=gap+rc+r_cm*10; r=r_cm*10
    k=m.acosh((D*D-r*r-rc*rc)/(2*r*rc)); return E,E*r_cm*k
for d_mm in (.05,.1):
    for gap in (8,12,18): print(d_mm,"mm sep",gap,"E,V0 kV",peek(d_mm/20,gap=gap))
V0=peek(.0025)[1]
for de in (1,.99,.94,.9,.85): print("delta",de,"V0",peek(.0025,de)[1])
def Iest(V,de=1,gap=12e-3): return .126*eps0*(2e-4/de)*V*(V-peek(.0025,de)[1]*1e3)/gap**2
for V in (6000,7000,8000):
    print(V,"I uA",Iest(V)*1e6,"sens V:",(Iest(V*1.01)/Iest(V)-1)*100,"sens -1% rho:",(Iest(V,.99)/Iest(V)-1)*100,"-9%:",(Iest(V,.91)/Iest(V)-1)*100,"-4.8%",(Iest(V,.952)/Iest(V)-1)*100)
sec("EHD")
for i in (10,20,30,50): T=i*1e-6*.012/2e-4; print(i,"uA T mN",T*1e3,"g",T/g*1e3)
print("d/mu N/A",.012/2e-4,"mN por uA",.06)
E=7000/.012; print("E V/m",E,"v ion",2e-4*E,"tiempo us",.012/(2e-4*E)*1e6,"viento 9 %:",900/(2e-4*E), "sep 8mm,18mm V/mm",7000/8,7000/18)
print("F/P N/kW",  (30e-6*.012/2e-4)/(7000*30e-6)*1e3)
print("peso .31 N",.31*g,"relacion",0.0018/(.31*g))
sec("balanza"); print("1 mg N",1e-6*g*1e0*1,"0.001g/0.15g %",.1/15*100," .01/.15",1/.15)
sec("LoRa")
def toa(n,sf=7,bw=125,cr=1,pre=8):
    s=2**sf/bw; return (pre+4.25+8+m.ceil((8*n-4*sf+28+16)/(4*sf))*(cr+4))*s
print("ToA 40",toa(40),"8",toa(8),"cuarto onda 433.5",299.792/433.5/4)
f=433.5
for d in (.5,1,2,3): 
    L_=32.44+20*m.log10(d)+20*m.log10(f); print(d,"km FSPL",round(L_,1),"Rx dBm",round(10+0+7-L_,1))
print("10 dBm mW",10**(1),"5dBm+5dB",10**((5+5)/10),"10dBm+5dBd mW",10**1.5)
sec("ruido")
s=.5; print("media ON de 85 muestras sigma/sqrt",s/m.sqrt(85))
print("muestras utiles por fase normal",(2-.3)*50,"bajo",(.5-.3)*50)
random.seed(1)
x=[23.1,22.6,23.4,22.9,23.5,22.8,23.0,23.3]; y=[.2,.1,.3,.2,.2,.3,.1,.2]
d=[a-b for a,b in zip(x,y)]; mu=sum(d)/len(d); sd=m.sqrt(sum((k-mu)**2 for k in d)/(len(d)-1)); print("difs",[round(k,2) for k in d],"media",mu,"s",sd,"u",sd/m.sqrt(len(d)))
print("prop. T=I d/mu: 3%,4%,10%",m.sqrt(3**2+4**2+10**2))
sec("masa/altura"); print("40+73+2+...",40+73)
sec("dinero"); 
sec("datos SD: 300 s*50*~80B MB",); print(4*3600*5*120/1e6,"MB espera 4h a 5/s de 120 B")
sec("campana 60 L y caudal"); print("fuerza tapa D=250 a 800 hPa desde 940:",14000*m.pi*.125**2,"N")
sec("ozono"); print("0.1 ppm en ug/m3",.1*48/24.06*1000)

# ---------------------------------------------------------------- version 3 (18-12-2026)
sec("v3: densidad desde el suelo de Madrid, suelo a 5, 15 y 25 C (no depende de la presion del suelo)")
def rel(h,T0): return (1-L*h/T0)**(g/(R*L)-1)
for h in (100,120,500,1000): print(h,"m baja %",[round(100*(1-rel(h,273.15+t)),2) for t in (5,15,25)])
sec("v3: ciclos (deteccion 10 m + 1 s; fin a 30 m | bajo: 5 m + 0,5 s; fin a 15 m)")
for h in (100,120,500,1000): print(h,"m caida s",round(h/9,1),"normal",ciclos(h,2,2,10,1,30),"bajo",ciclos(h,.5,.5,5,.5,15))
sec("v3: F2 0,5 A -> corriente maxima del generador a 12 V"); print(3.7*.5*.85/12,"A")
sec("v3: Peek con separacion maxima de 14 mm")
for d_mm in (.05,.1): print(d_mm,"mm sep 14 V0 kV",peek(d_mm/20,gap=14)[1])
print("chispa maxima para 14 mm con 25 %:",14/1.25,"mm")
sec("v3: radio 8 dBm"); print("mW",10**.8,"Rx a 1 km dBm",8+0+7-(32.44+20*m.log10(1)+20*m.log10(433.5)),"tierra 2 dBm + 5-6 dB:",2+5,2+6)
print("cuarto de onda 868 MHz mm",299.792/868/4*1000, "1 % de ciclo con 82 ms: una trama cada s",toa(40)/1000/.01)
sec("v3: campana de 930-950 a 800 hPa, temperatura constante"); print([round(100*(1-800/p),1) for p in (930,950)])
sec("v3: masa (hardware/masa.csv)"); print("peor caso 375,9 - 7 - 6 =",375.9-13,"; -13 mas =",375.9-26)
import csv, pathlib
f=pathlib.Path(__file__).resolve().parents[2]/"hardware"/"lista-de-materiales.csv"
if f.exists():
    sec("v3: dinero (hardware/lista-de-materiales.csv)")
    t={}; e=0
    for x in csv.DictReader(open(f,encoding="utf-8"),delimiter=";"):
        s=float(x["subtotal_eur"].replace(",",".") or 0); t[x["vuela"]]=t.get(x["vuela"],0)+s
        if x["vuela"]=="si" and "estimad" in x["nota"].lower(): e+=s
    print({k:round(v,2) for k,v in t.items()},"total",round(sum(t.values()),2),"estimado en vuelo",round(e,2),round(100*e/t["si"],1),"%")
