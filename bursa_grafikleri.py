import math
from pathlib import Path


def yol_agini_hazirla(cizge,konumlar):
    noktalar=[(boylam,enlem) for enlem,boylam in konumlar]
    yollar=[]
    gorulen=set()
    #Çift yönlü yolları arka planda bir kez çiz.
    for dugum,komsular in enumerate(cizge):
        for komsu,_ in komsular:
            kenar=(min(dugum,komsu),max(dugum,komsu))
            if kenar not in gorulen:
                gorulen.add(kenar)
                yollar.append((noktalar[dugum],noktalar[komsu]))

    return noktalar,yollar

def yol_agini_ciz(eksen,yollar,enlem):
    from matplotlib.collections import LineCollection

    eksen.add_collection(LineCollection(yollar,colors="#cbd0d5",linewidths=0.55))
    eksen.autoscale_view()
    eksen.set_aspect(1/math.cos(math.radians(enlem)),anchor="N")

def rotalari_ciz(cizge,konumlar,deneyler):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    noktalar,yollar=yol_agini_hazirla(cizge,konumlar)

    n=len(deneyler)
    yukseklik=5.2
    if n==1:
        yukseklik=5.9
    harita,eksenler=plt.subplots(1,n,figsize=(5*n,yukseklik),squeeze=False)
    harita.suptitle("Bursa Yol Ağı ve Rotalar",fontsize=17,fontweight="bold")
    enlem=konumlar[0][0]
    bicimler=[("En kısa yol","#13834b","-",1.9),
              ("Alternatif 1","#e47815","--",3.2),
              ("Alternatif 2","#7748bd","-",4.8)]
    for i,deney in enumerate(deneyler):
        eksen=eksenler[0][i]
        yol_agini_ciz(eksen,yollar,enlem)
        eksen.set_title(f"Rota {i+1}",fontweight="bold")
        eksen.set_xlabel("Boylam (°)")
        if i==0:
            eksen.set_ylabel("Enlem (°)")
        eksen.ticklabel_format(useOffset=False)
        eksen.xaxis.set_major_locator(MaxNLocator(5))
        eksen.yaxis.set_major_locator(MaxNLocator(5))

        #Daha geniş çizgiler ortak kesimlerde altta kalır.
        rotalar=[(deney["rota"],deney["mesafe"])]+deney["alternatifler"]
        for sira,(rota,mesafe) in enumerate(rotalar):
            if not rota:
                continue
            etiket,renk,cizgi,kalinlik=bicimler[sira]
            boylamlar=[]
            enlemler=[]
            for dugum in rota:
                boylam,enlem_nokta=noktalar[dugum]
                boylamlar.append(boylam)
                enlemler.append(enlem_nokta)
            eksen.plot(boylamlar,enlemler,color=renk,linestyle=cizgi,linewidth=kalinlik,
                       label=f"{etiket} ({mesafe} m)",zorder=4-sira)

        baslangic,hedef=deney["baslangic"],deney["hedef"]
        isaretler=[(baslangic,"#1766bf","o","Başlangıç"),(hedef,"#c8393c","X","Hedef")]
        for dugum,renk,isaret,etiket in isaretler:
            boylam,enlem_nokta=noktalar[dugum]
            eksen.scatter(boylam,enlem_nokta,c=renk,marker=isaret,s=62,edgecolors="white",
                          linewidths=0.8,label=etiket,zorder=5)
        eksen.legend(loc="upper center",bbox_to_anchor=(0.5,-0.18),ncol=2,fontsize=9,frameon=False)
    harita.text(0.5,0.035,"© OpenStreetMap contributors — ODbL",ha="center",fontsize=9)
    harita.subplots_adjust(left=0.06,right=0.985,top=0.86,bottom=0.21,wspace=0.19)
    return harita

def performansi_ciz(deneyler):
    import matplotlib.pyplot as plt

    grafik,eksen=plt.subplots(figsize=(9,5))
    algoritmalar=[("Dizi Dijkstra","#0072b2"),("Yığın Dijkstra","#d55e00"),("Bellman-Ford","#009e73")]
    genislik=0.24
    gecerli_olcum=False
    for i,(ad,renk) in enumerate(algoritmalar):
        konumlar=[]
        sureler=[]
        for sira,deney in enumerate(deneyler):
            ortalama=deney["sonuclar"][ad]["ortalama_ms"]
            if ortalama is not None:
                konumlar.append(sira+(i-1)*genislik)
                sureler.append(ortalama)
        cubuklar=eksen.bar(konumlar,sureler,width=genislik,color=renk,label=ad)
        eksen.bar_label(cubuklar,fmt="%.2f",padding=3,fontsize=9)
        if sureler:
            gecerli_olcum=True

    rota_konumlari=list(range(len(deneyler)))
    eksen.set_title("Rotalara Göre Algoritma Performansı",fontweight="bold",pad=12)
    eksen.set_xticks(rota_konumlari,[f"Rota {i+1}" for i in rota_konumlari])
    eksen.set_ylabel("Ortalama çalışma süresi (ms)")
    eksen.set_axisbelow(True)
    eksen.grid(axis="y",alpha=0.25)
    eksen.margins(y=0.20)
    eksen.legend(frameon=False)
    if not gecerli_olcum:
        eksen.text(0.5,0.5,"Geçerli ölçüm yok",ha="center",transform=eksen.transAxes)
    grafik.tight_layout()
    return grafik

def grafikleri_ciz(cizge,konumlar,deneyler,klasor="Bursa",goster=True):
    import matplotlib.pyplot as plt

    klasor=Path(klasor)
    harita=rotalari_ciz(cizge,konumlar,deneyler)
    performans=performansi_ciz(deneyler)
    harita.savefig(klasor/"rotalar.png",dpi=300)
    performans.savefig(klasor/"performans.png",dpi=300)
    if goster:
        plt.show()
    return harita,performans
