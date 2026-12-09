import csv
import json
import math
import time
from pathlib import Path

from Liste_Dijkstra import Dizi_Dijkstra
from bellman_ford import Bellman_Ford
from kontrol_algoritmasi import Kontrol_Dijkstra
from yigin_dijkstra import Dijkstra_yigin

CIKTI_KLASORU=Path("Bursa")
TEKRAR_SAYISI=7


def mesafe_hesapla(konum1,konum2):
    lat1,lon1=map(math.radians,konum1)
    lat2,lon2=map(math.radians,konum2)
    a=math.sin((lat2-lat1)/2)**2
    a+=math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return max(1,round(2*6371000*math.asin(math.sqrt(min(1,a)))))#githubdan movit benzeri sistemden çektim burdaki kodları daha sonra elle dönüştürdüm

def harita_yukle():
    with open("Bursa/bursa.json",encoding="utf-8") as dosya:
        veri=json.load(dosya)
    dugumler={}
    yollar=[]

    #Düğümleri ve yolları birbirinden ayır.
    for eleman in veri["elements"]:
        if eleman["type"]=="node":
            dugumler[eleman["id"]]=(eleman["lat"],eleman["lon"])
        elif eleman["type"]=="way":
            yollar.append(eleman)

    #OSM kimliklerini 0,1,2... şeklinde numaralandır. bu kısımları anlamadım yahu
    indeksler={}
    for i,kimlik in enumerate(dugumler):
        indeksler[kimlik]=i

    konumlar=list(dugumler.values())
    cizge=[{} for _ in dugumler]

    #yolları çizgeye aktar.
    for yol in yollar:
        etiketler=yol.get("tags",{})
        yon=etiketler.get("oneway")

        if "highway" not in etiketler:
            continue
        if yon is None and (etiketler.get("junction")=="roundabout" or etiketler["highway"]=="motorway"):
            yon="yes"
        noktalar=yol["nodes"]

        for i in range(len(noktalar)-1):
            u=indeksler.get(noktalar[i])
            v=indeksler.get(noktalar[i+1])

            if u is None or v is None or u==v:
                continue

            if yon=="-1":
                u,v=v,u

            agirlik=mesafe_hesapla(konumlar[u],konumlar[v])
            cizge[u][v]=min(agirlik,cizge[u].get(v,agirlik))

            #bağlantıyı çift yönlüde olmasını sağlıyor
            if yon not in ("yes","true","1","-1"):
                cizge[v][u]=min(agirlik,cizge[v].get(u,agirlik))

    #Kendi algoritmalarımızın kullandığı biçime dönüştürüyüyor
    cizge=[list(komsular.items()) for komsular in cizge]

    return cizge,konumlar


def gelen_kenarlari_bul(cizge):
    gelen_kenarlar=[[] for _ in cizge]
    for dugum,komsular in enumerate(cizge):
        for komsu,agirlik in komsular:
            gelen_kenarlar[komsu].append((dugum,agirlik))
    return gelen_kenarlar


def rotayi_bul(gelen_kenarlar,mesafeler,baslangic,hedef):
    if mesafeler[hedef]==math.inf:
        return []

    #Eşitliği sağlayan kenarlarla hedeften geriye git.
    rota=[hedef]
    while rota[-1]!=baslangic:
        dugum=rota[-1]
        for onceki,agirlik in gelen_kenarlar[dugum]:
            if mesafeler[onceki]+agirlik==mesafeler[dugum]:
                rota.append(onceki)
                break
        else:
            return []
    return rota[::-1]


def rota_mesafesi(cizge,rota,baslangic,hedef):
    if not rota or rota[0]!=baslangic or rota[-1]!=hedef:
        return None
    toplam=0
    for dugum,sonraki in zip(rota,rota[1:]):
        for komsu,agirlik in cizge[dugum]:
            if komsu==sonraki:
                toplam+=agirlik
                break
        else:
            return None
    return toplam


def alternatifleri_bul(cizge,rota,baslangic,hedef):
    alternatifler=[]
    bulunan_rotalar=[rota]
    kenar_sayisi=len(rota)-1
    deneme_sayisi=min(8,kenar_sayisi)

    #Her denemede asıl rotadan bir yönlü kenar çıkar.
    for i in range(1,deneme_sayisi+1):
        sira=i*kenar_sayisi//(deneme_sayisi+1)
        dugum,sonraki=rota[sira],rota[sira+1]
        gecici_cizge=cizge.copy()
        gecici_cizge[dugum]=[(komsu,agirlik) for komsu,agirlik in cizge[dugum] if komsu!=sonraki]

        mesafeler=Dijkstra_yigin(gecici_cizge,baslangic)
        if mesafeler[hedef]==math.inf:
            continue
        yeni_rota=rotayi_bul(gelen_kenarlari_bul(gecici_cizge),mesafeler,baslangic,hedef)
        uzunluk=rota_mesafesi(gecici_cizge,yeni_rota,baslangic,hedef)
        if uzunluk!=mesafeler[hedef]:
            raise ValueError("Alternatif rota doğrulanamadı.")
        if yeni_rota in bulunan_rotalar:
            continue
        bulunan_rotalar.append(yeni_rota)
        alternatifler.append((yeni_rota,uzunluk))
        if len(alternatifler)==2:
            break

    alternatifler.sort(key=lambda alternatif:alternatif[1])
    return alternatifler


def algoritmayi_olc(algoritma,cizge,gelen_kenarlar,baslangic,hedef,referans):
    olcumler=[]
    rota=[]
    for _ in range(TEKRAR_SAYISI):
        mesafe=None
        ayrinti=""
        #Sadece algoritmanın çalışma süresini ölç.
        baslama=time.perf_counter()
        try:
            mesafeler=algoritma(cizge,baslangic)
        except Exception as hata:
            sure_ms=(time.perf_counter()-baslama)*1000
            durum="ERROR"
            ayrinti=f"{type(hata).__name__} {hata}"
        else:
            sure_ms=(time.perf_counter()-baslama)*1000
            if isinstance(mesafeler,list) and len(mesafeler)==len(cizge):
                mesafe=mesafeler[hedef]
            if referans is None:
                durum="ERROR"
                ayrinti="NetworkX referansı alınamadı."
            elif not isinstance(mesafeler,list) or mesafeler!=referans:
                durum="FAILED"
                ayrinti="Mesafe listesi NetworkX ile uyuşmuyor."
            else:
                aday=rotayi_bul(gelen_kenarlar,mesafeler,baslangic,hedef)
                if mesafe==math.inf or rota_mesafesi(cizge,aday,baslangic,hedef)==mesafe:
                    durum="PASSED"
                    rota=aday
                else:
                    durum="FAILED"
                    ayrinti="Rota doğrulanamadı."
        olcumler.append((sure_ms,durum,mesafe,ayrinti))

    durumlar=[durum for _,durum,_,_ in olcumler]
    ortalama_ms=None
    if "ERROR" in durumlar:
        durum="ERROR"
    elif "FAILED" in durumlar:
        durum="FAILED"
    else:
        durum="PASSED"
        ortalama_ms=sum(sure for sure,_,_,_ in olcumler)/TEKRAR_SAYISI
    return {"durum":durum,"ortalama_ms":ortalama_ms,"rota":rota,"olcumler":olcumler}


def csv_yaz(deneyler,konumlar):
    with open(CIKTI_KLASORU/"rota_sonuclari.csv","w",newline="",encoding="utf-8") as dosya:
        yazici=csv.writer(dosya)
        yazici.writerow(["rota","baslangic","hedef","baslangic_enlem","baslangic_boylam",
                         "hedef_enlem","hedef_boylam","algoritma","tekrar","sure_ms","durum",
                         "mesafe_m","referans_m","algoritma_durumu","ortalama_ms",
                         "alternatif_1_m","alternatif_2_m","ayrinti"])
        for i,deney in enumerate(deneyler,1):
            baslangic,hedef=deney["baslangic"],deney["hedef"]
            alternatifler=[uzunluk for _,uzunluk in deney["alternatifler"]]
            alternatifler+=[None]*(2-len(alternatifler))
            for ad,sonuc in deney["sonuclar"].items():
                for tekrar,(sure,durum,mesafe,ayrinti) in enumerate(sonuc["olcumler"],1):
                    yazici.writerow([i,baslangic,hedef,*konumlar[baslangic],*konumlar[hedef],
                                     ad,tekrar,sure,durum,mesafe,deney["referans_m"],sonuc["durum"],
                                     sonuc["ortalama_ms"],*alternatifler,ayrinti])


def deneyleri_yap(cizge,konumlar):
    #Bursa verisinden seçilen başlangıç ve hedef indisleri.
    ciftler=[(2035,1420),(1993,2338),(254,2395)]
    algoritmalar=[("Dizi Dijkstra",Dizi_Dijkstra),("Yığın Dijkstra",Dijkstra_yigin),
                  ("Bellman-Ford",Bellman_Ford)]
    deneyler=[]
    gelen_kenarlar=gelen_kenarlari_bul(cizge)
    durum_sayilari={"PASSED":0,"FAILED":0,"ERROR":0}

    print("Düğüm sayısı =",len(cizge))
    print("Yönlü kenar sayısı =",sum(len(komsular) for komsular in cizge))
    for i,(baslangic,hedef) in enumerate(ciftler,1):
        print(f"\nRota {i} | {baslangic}->{hedef}")
        print(f"Başlangıç {konumlar[baslangic]} | Hedef {konumlar[hedef]}")
        referans=None
        referans_m=None
        try:
            liste=Kontrol_Dijkstra(cizge,baslangic)
            if not isinstance(liste,list) or len(liste)!=len(cizge) or liste[baslangic]!=0:
                raise ValueError("Referans mesafe listesi geçersiz.")
            referans=liste
            referans_m=referans[hedef]
        except Exception as hata:
            print(f"NetworkX | ERROR | {hata}")

        sonuclar={}
        rota=[]
        mesafe=None
        for ad,algoritma in algoritmalar:
            sonuc=algoritmayi_olc(algoritma,cizge,gelen_kenarlar,baslangic,hedef,referans)
            sonuclar[ad]=sonuc
            _,_,son_mesafe,_=sonuc["olcumler"][-1]
            mesafe_yazisi="-"
            if son_mesafe==math.inf:
                mesafe_yazisi="ulaşılamıyor"
            elif son_mesafe is not None:
                mesafe_yazisi=f"{son_mesafe} m"
            ortalama=sonuc["ortalama_ms"]
            sure_yazisi=f"{ortalama:.3f} ms" if ortalama is not None else "-"
            print(f"{ad} | {sonuc['durum']} | {mesafe_yazisi} | Ortalama {sure_yazisi}")
            for _,durum,_,ayrinti in sonuc["olcumler"]:
                durum_sayilari[durum]+=1
                if ayrinti:
                    print(f"  {durum} | {ayrinti}")
            if not rota and sonuc["durum"]=="PASSED":
                rota=sonuc["rota"]
                mesafe=son_mesafe

        alternatifler=alternatifleri_bul(cizge,rota,baslangic,hedef) if rota else []
        for sira,(_,uzunluk) in enumerate(alternatifler,1):
            print(f"Alternatif {sira} | {uzunluk} m")
        if not alternatifler:
            print("Denemelerde alternatif bulunamadı.")
        deneyler.append({"baslangic":baslangic,"hedef":hedef,"rota":rota,"mesafe":mesafe,
                         "referans_m":referans_m,"alternatifler":alternatifler,"sonuclar":sonuclar})

    planlanan=len(ciftler)*len(algoritmalar)*TEKRAR_SAYISI
    print(f"\n{len(ciftler)} rota, {planlanan} ölçüm | PASSED {durum_sayilari['PASSED']} | "
          f"FAILED {durum_sayilari['FAILED']} | ERROR {durum_sayilari['ERROR']}")
    print("Alternatifler kenar çıkarma denemelerinden gelir. İkinci ve üçüncü en kısa yol garantisi yoktur.")
    return deneyler


def grafikleri_ciz(cizge,konumlar,deneyler):
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.ticker import MaxNLocator

    noktalar=[(boylam,enlem) for enlem,boylam in konumlar]
    yollar=[]
    gorulen=set()
    #Arka planda çift yönlü yolları bir kez çiz.
    for dugum,komsular in enumerate(cizge):
        for komsu,_ in komsular:
            kenar=(min(dugum,komsu),max(dugum,komsu))
            if kenar not in gorulen:
                gorulen.add(kenar)
                yollar.append((noktalar[dugum],noktalar[komsu]))

    harita,eksenler=plt.subplots(1,len(deneyler),figsize=(15,5.2))
    harita.suptitle("Bursa Yol Ağı ve Rotalar",fontsize=17,fontweight="bold")
    enlem=konumlar[0][0]
    for i,(eksen,deney) in enumerate(zip(eksenler,deneyler),1):
        eksen.add_collection(LineCollection(yollar,colors="#cbd0d5",linewidths=0.55))
        eksen.autoscale_view()
        eksen.set_aspect(1/math.cos(math.radians(enlem)),anchor="N")
        eksen.set_title(f"Rota {i}",fontweight="bold")
        eksen.set_xlabel("Boylam (°)")
        if i==1:
            eksen.set_ylabel("Enlem (°)")
        eksen.ticklabel_format(useOffset=False)
        eksen.xaxis.set_major_locator(MaxNLocator(5))
        eksen.yaxis.set_major_locator(MaxNLocator(5))

        #Ortak kesimlerde alternatifler yeşil çizginin kenarından görünsün.
        rotalar=[]
        if deney["rota"]:
            rotalar.append((deney["rota"],deney["mesafe"],"En kısa yol","#13834b","-",1.9,4))
        renkler=[("#e47815","--",3.2,3),("#7748bd","-",4.8,2)]
        for sira,(rota,mesafe) in enumerate(deney["alternatifler"]):
            renk,bicim,kalinlik,katman=renkler[sira]
            rotalar.append((rota,mesafe,f"Alternatif {sira+1}",renk,bicim,kalinlik,katman))
        for rota,mesafe,etiket,renk,bicim,kalinlik,katman in rotalar:
            boylamlar,enlemler=zip(*(noktalar[dugum] for dugum in rota))
            eksen.plot(boylamlar,enlemler,color=renk,linestyle=bicim,linewidth=kalinlik,
                       label=f"{etiket} ({mesafe} m)",zorder=katman)

        for dugum,renk,isaret,etiket in ((deney["baslangic"],"#1766bf","o","Başlangıç"),
                                        (deney["hedef"],"#c8393c","X","Hedef")):
            boylam,enlem_nokta=noktalar[dugum]
            eksen.scatter(boylam,enlem_nokta,c=renk,marker=isaret,s=62,edgecolors="white",
                          linewidths=0.8,label=etiket,zorder=5)
        eksen.legend(loc="upper center",bbox_to_anchor=(0.5,-0.18),ncol=2,fontsize=9,frameon=False)
    harita.text(0.5,0.035,"© OpenStreetMap contributors — ODbL",ha="center",fontsize=9)
    harita.subplots_adjust(left=0.06,right=0.985,top=0.86,bottom=0.21,wspace=0.19)
    harita.savefig(CIKTI_KLASORU/"rotalar.png",dpi=300)

    grafik,eksen=plt.subplots(figsize=(9,5))
    algoritmalar=[("Dizi Dijkstra","#0072b2"),("Yığın Dijkstra","#d55e00"),("Bellman-Ford","#009e73")]
    konumlar=list(range(len(deneyler)))
    genislik=0.24
    gecerli_olcum=False
    for i,(ad,renk) in enumerate(algoritmalar):
        sutunlar=[]
        sureler=[]
        for konum,deney in enumerate(deneyler):
            sonuc=deney["sonuclar"][ad]
            if sonuc["durum"]=="PASSED" and sonuc["ortalama_ms"] is not None:
                sutunlar.append(konum+(i-1)*genislik)
                sureler.append(sonuc["ortalama_ms"])
        cubuklar=eksen.bar(sutunlar,sureler,width=genislik,color=renk,label=ad)
        eksen.bar_label(cubuklar,fmt="%.2f",padding=3,fontsize=9)
        if sureler:
            gecerli_olcum=True

    eksen.set_title("Rotalara Göre Algoritma Performansı",fontweight="bold",pad=12)
    eksen.set_xticks(konumlar,[f"Rota {i+1}" for i in konumlar])
    eksen.set_ylabel("Ortalama çalışma süresi (ms)")
    eksen.set_axisbelow(True)
    eksen.grid(axis="y",alpha=0.25)
    eksen.margins(y=0.20)
    eksen.legend(frameon=False)
    if not gecerli_olcum:
        eksen.text(0.5,0.5,"Geçerli ölçüm yok",ha="center",transform=eksen.transAxes)
    grafik.tight_layout()
    grafik.savefig(CIKTI_KLASORU/"performans.png",dpi=300)
    plt.show()

if __name__=="__main__":
    cizge,konumlar=harita_yukle()
    deneyler=deneyleri_yap(cizge,konumlar)
    csv_yaz(deneyler,konumlar)
    grafikleri_ciz(cizge,konumlar,deneyler)
