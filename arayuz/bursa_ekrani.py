import math
from queue import SimpleQueue
from threading import Thread
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from bursa_grafikleri import yol_agini_ciz,yol_agini_hazirla
from kontrol_algoritmasi import Kontrol_Dijkstra
from rota import algoritmayi_olc,gelen_kenarlari_bul

algoritmalar={"Dizi Dijkstra":Dizi_Dijkstra,"Yığın Dijkstra":Dijkstra_yigin,"Bellman-Ford":Bellman_Ford}
rota_renkleri=("#1766bf","#d55e00","#168153")
uc_renkleri=("#1766bf","#b22a39")

def mesafeyi_yaz(mesafe):
    if mesafe==math.inf:
        return "∞"
    if mesafe is None:
        return "—"
    if type(mesafe) not in (int,float) or mesafe!=mesafe:
        return "geçersiz"
    return str(mesafe)

def secilecek_uc(uclar,duzenlenen):
    if duzenlenen is not None:
        return duzenlenen
    if uclar[0] is None:
        return 0
    if uclar[1] is None:
        return 1
    return None

def yakin_dugum_bul(konum,konumlar,bagli_dugumler,mesafe_hesapla):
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

def bursa_ekrani(sayfa,cizge,konumlar,mesafe_hesapla):
    durum=tk.StringVar(master=sayfa,value="hazır")
    secim_yazisi=tk.StringVar(master=sayfa)
    bilgi=tk.StringVar(master=sayfa)
    uclar=[None,None]
    duzenlenen=None
    calisiyor=False
    iptal_edildi=False
    sonuc=None
    kuyruk=SimpleQueue()
    rota_secimleri=[tk.BooleanVar(master=sayfa,value=True) for _ in algoritmalar]
    rota_dugmeleri=[]
    secim_dugmeleri=[]
    araclar=ttk.Frame(sayfa,style="Sayfa.TFrame")
    araclar.pack(fill="x",pady=(0,4))
    ttk.Label(sayfa,textvariable=secim_yazisi).pack(anchor="w")
    ttk.Label(sayfa,textvariable=durum).pack(anchor="w")
    harita_alani=ttk.Frame(sayfa,style="Sayfa.TFrame")
    harita_alani.pack(fill="both",expand=True)
    ttk.Label(sayfa,text="© OpenStreetMap contributors — ODbL").pack(anchor="w")
    ttk.Label(sayfa,textvariable=bilgi,wraplength=770).pack(anchor="w",pady=(2,4))

    sutunlar=("Algoritma","Mesafe (m)","Süre (ms)","Durum")
    tablo=ttk.Treeview(sayfa,columns=sutunlar,show="headings",height=3)
    for sutun in sutunlar:
        tablo.heading(sutun,text=sutun)
        tablo.column(sutun,anchor="center",width=130)
    for etiket,renk in (("PASSED","#17613b"),("FAILED","#a12527"),("ERROR","#925007")):
        tablo.tag_configure(etiket,foreground=renk)
    tablo.pack(fill="x")
    secenekler=ttk.Frame(sayfa,style="Sayfa.TFrame")
    secenekler.pack(fill="x",pady=(4,0))

    def rotalari_goster():
        rotalar=[]
        for ad,secim,dugme in zip(algoritmalar,rota_secimleri,rota_dugmeleri):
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
        tablo.delete(*tablo.get_children())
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
        dugum=yakin_dugum_bul(konum,konumlar,bagli_dugumler,mesafe_hesapla)
        if dugum is None:
            durum.set("yol ağına daha yakın bir nokta seç")
            return
        duzenlenen=None
        if uclar[sira]!=dugum:
            uclar[sira]=dugum
            eski_sonucu_temizle()
        durum.set("şimdi haritada hedefi seç" if uclar[1] is None else "hazır")

    def uc_degistir(sira):
        nonlocal duzenlenen
        duzenlenen=sira
        durum.set("yeni başlangıç noktasını seç" if sira==0 else "yeni hedef noktasını seç")

    def uclari_ayarla(baslangic,hedef):
        nonlocal duzenlenen
        duzenlenen=None
        uclar[:]=[baslangic,hedef]
        eski_sonucu_temizle()
        durum.set("hazır")

    def yer_degistir():
        if None in uclar:
            durum.set("yer değiştirmek için önce iki nokta seç")
            return
        uclari_ayarla(uclar[1],uclar[0])

    def sonucu_goster(veri):
        nonlocal sonuc
        sonuc=veri
        referans=veri["referans_m"]
        if referans is None:
            mesaj=f"NetworkX: referans alınamadı. {veri['referans_hatasi']}"
        elif referans==math.inf:
            mesaj="NetworkX: ∞"
        else:
            mesaj=f"NetworkX: {referans} m"
        ayrintilar=[]
        for ad in algoritmalar:
            olcum=veri["sonuclar"][ad]
            sure=olcum["ortalama_ms"]
            if sure is None and olcum["olcumler"]:
                sure=olcum["olcumler"][-1][0]
            tablo.insert("","end",values=(ad,mesafeyi_yaz(olcum["mesafe"]),
                         f"{sure:.3f}".replace(".",",") if sure is not None else "—",
                         olcum["durum"]),tags=(olcum["durum"],))
            if olcum["durum"]!="PASSED" and olcum["olcumler"]:
                ayrintilar.append(f"{ad}: {olcum['olcumler'][-1][3]}")
        bilgi.set("  ".join([mesaj]+ayrintilar))
        rotalari_goster()

    def rotayi_hesapla(baslangic,hedef):
        #pencereyi ana döngü günceller
        try:
            negatif_kenar_var=any(agirlik<0 for komsular in cizge for _,agirlik in komsular)
            if negatif_kenar_var and Bellman_Ford(cizge,baslangic) is None:
                raise ValueError("Başlangıçtan ulaşılabilen negatif çevrim var.")

            gelen_kenarlar=gelen_kenarlari_bul(cizge)
            referans=None
            referans_hatasi=""
            try:
                mesafeler=Kontrol_Dijkstra(cizge,baslangic)
                if (not isinstance(mesafeler,list) or len(mesafeler)!=len(cizge) or mesafeler[baslangic]!=0
                        or any(type(mesafe) not in (int,float) or not mesafe>-math.inf for mesafe in mesafeler)):
                    raise ValueError("Referans mesafe listesi geçersiz.")
                referans=mesafeler
            except Exception as hata:
                referans_hatasi=str(hata)

            sonuclar={}
            for ad,algoritma in algoritmalar.items():
                sonuclar[ad]=algoritmayi_olc(algoritma,cizge,gelen_kenarlar,baslangic,hedef,referans,tekrar_sayisi=1)
            referans_m=referans[hedef] if referans is not None else None
            veri={"sonuclar":sonuclar,"referans_m":referans_m,"referans_hatasi":referans_hatasi}
        except Exception as hata:
            kuyruk.put((None,str(hata)))
        else:
            kuyruk.put((veri,None))

    def sonucu_bekle():
        nonlocal calisiyor
        if kuyruk.empty():
            sayfa.after(40,sonucu_bekle)
            return
        veri,hata=kuyruk.get()
        calisiyor=False
        for dugme in secim_dugmeleri:
            dugme.state(["!disabled"])
        iptal.state(["disabled"])
        if iptal_edildi:
            durum.set("iptal edildi")
        elif hata is not None:
            durum.set(f"ERROR: {hata}")
        else:
            durum.set("hesaplama tamamlandı")
            sonucu_goster(veri)

    def iptal_et():
        nonlocal iptal_edildi
        iptal_edildi=True
        iptal.state(["disabled"])
        durum.set("hesap sonucu gösterilmeyecek")

    def baslat():
        nonlocal calisiyor,duzenlenen,iptal_edildi
        if calisiyor:
            return
        if None in uclar:
            durum.set("rotayı hesaplamak için başlangıç ve hedef seç")
            return
        calisiyor=True
        iptal_edildi=False
        duzenlenen=None
        eski_sonucu_temizle()
        for dugme in secim_dugmeleri:
            dugme.state(["disabled"])
        iptal.state(["!disabled"])
        durum.set("rota hesaplanıyor")
        Thread(target=rotayi_hesapla,args=tuple(uclar),daemon=True).start()
        sayfa.after(40,sonucu_bekle)

    secim_islemleri=(("Başlangıcı değiştir",lambda:uc_degistir(0)),
                    ("Hedefi değiştir",lambda:uc_degistir(1)),
                    ("Yer değiştir",yer_degistir),("Temizle",lambda:uclari_ayarla(None,None)),
                    ("Rotayı hesapla",baslat))
    for yazi,islev in secim_islemleri:
        dugme=ttk.Button(araclar,text=yazi,command=islev)
        dugme.pack(side="left",padx=(0,4))
        secim_dugmeleri.append(dugme)
    iptal=ttk.Button(araclar,text="İptal et",command=iptal_et,state="disabled")
    iptal.pack(side="left")
    stil=ttk.Style(sayfa)
    for sira,ad in enumerate(algoritmalar):
        bicim=f"Rota{sira}.TCheckbutton"
        stil.configure(bicim,foreground=rota_renkleri[sira])
        dugme=ttk.Checkbutton(secenekler,text=ad,variable=rota_secimleri[sira],
                             command=rotalari_goster,style=bicim)
        dugme.pack(side="left",padx=(0,8))
        rota_dugmeleri.append(dugme)
    katmanlari_ciz=bursa_haritasi(harita_alani,cizge,konumlar,haritaya_tiklandi)
    secimleri_goster()
    rotalari_goster()

def uygulamayi_baslat(cizge,konumlar,ornek_ciftler,mesafe_hesapla):
    if not konumlar or not any(cizge):
        raise ValueError("Bursa yol verisi boş")
    try:
        pencere=tk.Tk()
    except tk.TclError as hata:
        raise SystemExit(f"ERROR: Tkinter grafik oturumuna bağlanamadı. {hata}") from hata
    pencere.title("Yol İyesi - Bursa")
    pencere.geometry("1100x700")
    pencere.minsize(850,550)
    pencere.configure(background="white")
    stil=ttk.Style(pencere)
    stil.theme_use("clam")
    stil.configure("Sayfa.TFrame",background="white")
    stil.configure("TLabel",background="white")
    stil.configure("TCheckbutton",background="white")
    sayfa=ttk.Frame(pencere,style="Sayfa.TFrame",padding=12)
    sayfa.pack(fill="both",expand=True)
    bursa_ekrani(sayfa,cizge,konumlar,mesafe_hesapla)
    pencere.mainloop()
