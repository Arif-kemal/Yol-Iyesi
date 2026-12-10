import math
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from bursa_grafikleri import yol_agini_ciz,yol_agini_hazirla
from harita import harita_yukle,mesafe_hesapla,ornek_ciftler
from test_ekrani import algoritma_adlari,mesafeyi_yaz,tablo_olustur,tabloyu_temizle
#hazır repolardı ve hazır haritayı jsondan çekiyorujm ve kullanıyorum
rota_renkleri=("#1766bf","#d55e00","#168153")
uc_renkleri=("#1766bf","#b22a39")

def secilecek_uc(uclar,duzenlenen):
    if duzenlenen is not None:
        return duzenlenen
    if uclar[0] is None:
        return 0
    if uclar[1] is None:
        return 1
    return None

def yakin_dugum_bul(konum,konumlar,bagli_dugumler):
    secilen=None
    en_yakin=math.inf
    enlem,boylam=konum
    boylam_olcegi=math.cos(math.radians(enlem))
    for dugum in bagli_dugumler:
        dugum_enlemi,dugum_boylami=konumlar[dugum]
        fark=(enlem-dugum_enlemi)**2+((boylam-dugum_boylami)*boylam_olcegi)**2
        if fark<en_yakin:
            en_yakin=fark
            secilen=dugum
    if secilen is not None and mesafe_hesapla(konum,konumlar[secilen])>100:
        return None
    return secilen

def bursa_haritasi(ebeveyn,cizge,konumlar,tiklandi):
    noktalar,yollar=yol_agini_hazirla(cizge,konumlar)
    bagli_dugumler=set()
    for dugum,komsular in enumerate(cizge):
        for komsu,_ in komsular:
            bagli_dugumler.add(dugum)
            bagli_dugumler.add(komsu)
    bagli_dugumler=sorted(bagli_dugumler)
    figur=Figure(figsize=(9,3.1),facecolor="white")
    figur.subplots_adjust(left=0.02,right=0.98,bottom=0.02,top=0.98)
    eksen=figur.subplots()
    yol_agini_ciz(eksen,yollar,konumlar[0][0])
    eksen.set_axis_off()
    eksen.set_autoscale_on(False)
    tuval=FigureCanvasTkAgg(figur,master=ebeveyn)
    tuval.get_tk_widget().pack(fill="both",expand=True)
    katmanlar=[]
    surukleme=None
    def katmanlari_ciz(uclar,rotalar):
        for katman in katmanlar:
            katman.remove()
        katmanlar.clear()
        #üst üste gelen rotaları farklı çizgi kalınlıklarıyla görünür tut
        for sira,rota in enumerate(rotalar):
            if len(rota)>1:
                boylam,enlem=zip(*(noktalar[dugum] for dugum in rota))
                cizgi,=eksen.plot(boylam,enlem,color=rota_renkleri[sira],linewidth=5.4-1.7*sira,
                                 zorder=3+sira)
                katmanlar.append(cizgi)
        for sira,dugum in enumerate(uclar):
            if dugum is not None:
                x,y=noktalar[dugum]
                isaret=eksen.scatter(x,y,marker="o" if sira==0 else "X",c=uc_renkleri[sira],
                                   s=100 if sira==0 else 54,edgecolors="white",zorder=8+sira)
                katmanlar.append(isaret)
        tuval.draw_idle()

    def basildi(olay):
        nonlocal surukleme
        if olay.inaxes!=eksen:
            return
        if olay.button==1:
            tiklandi((olay.ydata,olay.xdata),bagli_dugumler)
        elif olay.button==3:
            surukleme=(olay.x,olay.y,eksen.get_xlim(),eksen.get_ylim())

    def birakildi(_olay):
        nonlocal surukleme
        surukleme=None

    def kaydir(olay):
        if surukleme is not None:
            x,y,(sol,sag),(alt,ust)=surukleme
            dx=(x-olay.x)*(sag-sol)/eksen.bbox.width
            dy=(y-olay.y)*(ust-alt)/eksen.bbox.height
            eksen.set_xlim(sol+dx,sag+dx)
            eksen.set_ylim(alt+dy,ust+dy)
            tuval.draw_idle()
    def yakinlastir(olay):
        if olay.inaxes!=eksen or olay.step==0:
            return
        oran=0.8 if olay.step>0 else 1.25
        sol,sag=eksen.get_xlim()
        alt,ust=eksen.get_ylim()
        x,y=olay.xdata,olay.ydata
        eksen.set_xlim(x+(sol-x)*oran,x+(sag-x)*oran)
        eksen.set_ylim(y+(alt-y)*oran,y+(ust-y)*oran)
        tuval.draw_idle()
    tuval.mpl_connect("button_press_event",basildi)
    tuval.mpl_connect("button_release_event",birakildi)
    tuval.mpl_connect("motion_notify_event",kaydir)
    tuval.mpl_connect("scroll_event",yakinlastir)
    tuval.draw_idle()
    return katmanlari_ciz

def bursa_ekrani(sayfa,calistir,iptal_et,dugmeler,proje_klasoru):
    try:
        cizge,konumlar=harita_yukle(proje_klasoru/"Bursa/bursa.json")
        if not konumlar or not any(cizge):
            raise ValueError("Yol verisi boş.")
    except (OSError,ValueError,KeyError,TypeError) as hata:
        ttk.Label(sayfa,text=f"Çalışma hatası. Bursa haritası yüklenemedi. {hata}",
                  wraplength=750).pack(anchor="w")
        return

    durum=tk.StringVar(master=sayfa,value="Hazır")#bu kısım doğrudan sistemi dizayn ediyor
    secim_yazisi=tk.StringVar(master=sayfa)
    bilgi=tk.StringVar(master=sayfa)
    uclar=[None,None]
    duzenlenen=None
    calisiyor=False
    sonuc=None
    rota_secimleri=[tk.BooleanVar(master=sayfa,value=True) for _ in algoritma_adlari]
    rota_dugmeleri=[]
    secim_dugmeleri=[]
    araclar=ttk.Frame(sayfa,style="Sayfa.TFrame")
    araclar.pack(fill="x",pady=(0,4))
    ttk.Label(sayfa,textvariable=secim_yazisi).pack(anchor="w")
    ttk.Label(sayfa,textvariable=durum,wraplength=750).pack(anchor="w")
    harita_alani=ttk.Frame(sayfa,style="Sayfa.TFrame")
    harita_alani.pack(fill="both",expand=True)
    ttk.Label(sayfa,text="Tekerlekle yakınlaştır, sağ tuşla sürükle.  © OpenStreetMap contributors — ODbL").pack(anchor="w")
    ttk.Label(sayfa,textvariable=bilgi,wraplength=750).pack(anchor="w",pady=(2,4))
    tablo=tablo_olustur(sayfa,[("Algoritma",160),("Mesafe (m)",100),("Süre (ms)",100),("Durum",105)],3)
    secenekler=ttk.Frame(sayfa,style="Sayfa.TFrame")
    secenekler.pack(fill="x",pady=(4,0))
    ttk.Label(sayfa,text="Rotalar, algoritmaların mesafe listelerinden yeniden oluşturulur.").pack(anchor="w")

    def rotalari_goster():
        rotalar=[]
        for ad,secim,dugme in zip(algoritma_adlari,rota_secimleri,rota_dugmeleri):
            rota=[]
            if sonuc is not None:
                olcum=sonuc["sonuclar"][ad]
                if olcum["durum"]=="PASSED":
                    rota=olcum["rota"]
            dugme.state(["!disabled"] if len(rota)>1 else ["disabled"])
            rotalar.append(rota if secim.get() else [])
        katmanlari_ciz(uclar,rotalar)
    def secimleri_goster():
        yazilar=[]
        for ad,dugum in zip(("Başlangıç","Hedef"),uclar):
            if dugum is None:
                yazilar.append(f"{ad}: —")
            else:
                enlem,boylam=konumlar[dugum]
                yazilar.append(f"{ad}: {dugum} ({enlem:.6f}°, {boylam:.6f}°)")
        secim_yazisi.set("    ".join(yazilar))
    def eski_sonucu_temizle():
        nonlocal sonuc
        sonuc=None
        tabloyu_temizle(tablo)
        bilgi.set("")
        secimleri_goster()
        rotalari_goster()
    def haritaya_tiklandi(konum,bagli_dugumler):
        nonlocal duzenlenen
        if calisiyor:
            return
        sira=secilecek_uc(uclar,duzenlenen)
        if sira is None:
            return
        dugum=yakin_dugum_bul(konum,konumlar,bagli_dugumler)
        if dugum is None:
            durum.set("yol ağına daha yakın bir nokta seç")
            return
        duzenlenen=None
        if uclar[sira]!=dugum:
            uclar[sira]=dugum
            eski_sonucu_temizle()
        durum.set("şimdi haritada hedefi seç" if uclar[1] is None else "Hazır")
    def uc_degistir(sira):
        nonlocal duzenlenen
        duzenlenen=sira
        durum.set("yeni başlangıç noktasını seç" if sira==0 else "yeni bir hedef noktasını seç")

    def uclari_ayarla(baslangic,hedef):
        nonlocal duzenlenen
        duzenlenen=None
        uclar[:]=[baslangic,hedef]
        eski_sonucu_temizle()
        durum.set("Hazır")
    def yer_degistir():
        if None in uclar:
            durum.set("Yer değiştirmek için önce iki nokta seç.")
            return
        uclari_ayarla(uclar[1],uclar[0])
    def bildir(tur,veri):
        nonlocal sonuc
        if tur=="hata":
            bilgi.set(f"rotayı hesaplıyamadık {veri}")
        elif tur=="rota":
            sonuc=veri
            referans=veri["referans_m"]
            mesaj=f"NetworkX referansı: {mesafeyi_yaz(referans)}"
            if referans is None:
                mesaj=f"NetworkX referansı alınamadı {veri['referans_hatasi']}"
            elif referans==math.inf:
                mesaj="NetworkX referansı: ∞ seçilen noktalar arasında ulaşılabilir bir yol bulunamadı bunun sebebi hartanın eksik olması olabilir"
            else:
                mesaj+=f" m. doğrulanan en kısa mesafe: {veri['mesafe']} m." if veri["mesafe"] is not None else " m."
            ayrintilar=[]
            for ad in algoritma_adlari:
                olcum=veri["sonuclar"][ad]
                sure=olcum["ortalama_ms"]
                if sure is None and olcum["olcumler"]:
                    sure=sum(o[0] for o in olcum["olcumler"])/len(olcum["olcumler"])
                tablo.insert("","end",values=(ad,mesafeyi_yaz(olcum["mesafe"]),
                             f"{sure:.3f}".replace(".",",") if sure is not None else "—",
                             olcum["durum"]),tags=(olcum["durum"],))
                if olcum["durum"]!="PASSED" and olcum["olcumler"]:
                    ayrintilar.append(f"{ad}: {olcum['olcumler'][-1][3]}")
            bilgi.set("  ".join([mesaj]+ayrintilar))
            rotalari_goster()
    def bitir(_kod):
        nonlocal calisiyor
        calisiyor=False
        for dugme in secim_dugmeleri:
            dugme.state(["!disabled"])
    def baslat():
        nonlocal calisiyor,duzenlenen
        if None in uclar:
            durum.set("rotayı hesaplamak için başlangıç ve hedef seçiniz")
            return
        if calistir("rota",[str(uc) for uc in uclar],durum,bildir,bitir,iptal):
            calisiyor=True
            duzenlenen=None
            eski_sonucu_temizle()
            for dugme in secim_dugmeleri:
                dugme.state(["disabled"])
    secim_islemleri=(("Başlangıcı değiştir",lambda:uc_degistir(0)),
                    ("Hedefi değiştir",lambda:uc_degistir(1)),
                    ("Yer değiştir",yer_degistir),("Temizle",lambda:uclari_ayarla(None,None)))
    for yazi,islev in secim_islemleri:
        dugme=ttk.Button(araclar,text=yazi,command=islev)
        dugme.pack(side="left",padx=(0,4))
        secim_dugmeleri.append(dugme)
    hesapla=ttk.Button(araclar,text="Rotayı hesapla",command=baslat)
    hesapla.pack(side="left",padx=(0,4))
    dugmeler.append(hesapla)
    ornekler=ttk.Menubutton(araclar,text="Örnek rotalar")
    menu=tk.Menu(ornekler,tearoff=False)
    for baslangic,hedef in ornek_ciftler:
        menu.add_command(label=f"{baslangic} → {hedef}",command=lambda a=baslangic,b=hedef:uclari_ayarla(a,b))
    ornekler.configure(menu=menu)
    ornekler.pack(side="left",padx=(0,4))
    secim_dugmeleri.append(ornekler)
    iptal=ttk.Button(araclar,text="İptal et",command=iptal_et,state="disabled")
    iptal.pack(side="left")
    stil=ttk.Style(sayfa)
    for sira,ad in enumerate(algoritma_adlari):
        bicim=f"Rota{sira}.TCheckbutton"
        stil.configure(bicim,foreground=rota_renkleri[sira])
        dugme=ttk.Checkbutton(secenekler,text=ad,variable=rota_secimleri[sira],
                             command=rotalari_goster,style=bicim)
        dugme.pack(side="left",padx=(0,8))
        rota_dugmeleri.append(dugme)
    katmanlari_ciz=bursa_haritasi(harita_alani,cizge,konumlar,haritaya_tiklandi)
    secimleri_goster()
    rotalari_goster()
