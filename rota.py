import math
import time
from Liste_Dijkstra import Dizi_Dijkstra
from bellman_ford import Bellman_Ford
from kontrol_algoritmasi import Kontrol_Dijkstra
from yigin_dijkstra import Dijkstra_yigin

def gelen_kenarlari_bul(cizge):
    gelen_kenarlar=[[] for _ in cizge]
    for dugum,komsular in enumerate(cizge):
        for komsu,agirlik in komsular:
            gelen_kenarlar[komsu].append((dugum,agirlik))
    return gelen_kenarlar

def rotayi_bul(gelen_kenarlar,mesafeler,baslangic,hedef):
    if mesafeler[hedef]==math.inf:
        return []
    #mesafe geriye doğru kontrol ederiz
    #sonreki rotada doğru olanı tutar
    sonraki=[-1]*len(mesafeler)
    sonraki[hedef]=hedef
    bekleyen=[hedef]
    while bekleyen:
        dugum=bekleyen.pop()
        if dugum==baslangic:
            rota=[baslangic]
            while dugum!=hedef:
                dugum=sonraki[dugum]
                rota.append(dugum)
            return rota
        for onceki,agirlik in reversed(gelen_kenarlar[dugum]):
            if sonraki[onceki]==-1 and mesafeler[onceki]+agirlik==mesafeler[dugum]:
                sonraki[onceki]=dugum
                bekleyen.append(onceki)
    return []

def rota_mesafesi(cizge,rota,baslangic,hedef):
    if not rota or rota[0]!=baslangic or rota[-1]!=hedef:
        return None
    for dugum in rota:
        if type(dugum)!=int or not 0<=dugum<len(cizge):
            return None

    toplam=0
    for i in range(len(rota)-1):
        dugum,sonraki=rota[i],rota[i+1]
        #düğümler arasında en hafif olanı kullanıyoruz
        agirlik=min((agirlik for komsu,agirlik in cizge[dugum] if komsu==sonraki),default=None)
        if agirlik is None:
            return None
        toplam+=agirlik
    return toplam

def alternatifleri_bul(cizge,rota,baslangic,hedef):
    alternatifler=[]
    bulunan_rotalar=[rota]
    kenar_sayisi=len(rota)-1
    deneme_sayisi=min(8,kenar_sayisi)
    for i in range(1,deneme_sayisi+1):
        sira=i*kenar_sayisi//(deneme_sayisi+1)
        dugum,sonraki=rota[sira],rota[sira+1]
        gecici_cizge=cizge.copy()
        gecici_cizge[dugum]=[(komsu,agirlik) for komsu,agirlik in cizge[dugum] if komsu!=sonraki]
        mesafeler=Dijkstra_yigin(gecici_cizge,baslangic)
        if mesafeler[hedef]==math.inf:
            continue
        gelen_kenarlar=gelen_kenarlari_bul(gecici_cizge)
        yeni_rota=rotayi_bul(gelen_kenarlar,mesafeler,baslangic,hedef)
        uzunluk=rota_mesafesi(gecici_cizge,yeni_rota,baslangic,hedef)
        if uzunluk!=mesafeler[hedef]:
            raise ValueError("Alternatif rota doğrulanamadı.")
        if yeni_rota in bulunan_rotalar:
            continue
        bulunan_rotalar.append(yeni_rota)
        alternatifler.append((yeni_rota,uzunluk))
        if len(alternatifler)==2:
            if alternatifler[1][1]<alternatifler[0][1]:
                alternatifler[0],alternatifler[1]=alternatifler[1],alternatifler[0]
            break
    return alternatifler

def algoritmayi_olc(algoritma,cizge,gelen_kenarlar,baslangic,hedef,referans,tekrar_sayisi=7):
    olcumler=[]
    basarili_sureler=[]
    genel_durum="PASSED"
    for _ in range(tekrar_sayisi):
        rota=[]
        mesafe=None
        ayrinti=""
        #sdece algoritma çağrısını ölçüyoruz
        basla=time.perf_counter()
        try:
            mesafeler=algoritma(cizge,baslangic)
        except Exception as hata:
            sure=(time.perf_counter()-basla)*1000
            durum="ERROR"
            ayrinti=str(hata)
        else:
            sure=(time.perf_counter()-basla)*1000
            if isinstance(mesafeler,list) and len(mesafeler)==len(cizge):
                if all(type(uzaklik) in (int,float) for uzaklik in mesafeler):
                    mesafe=mesafeler[hedef]
                    rota=rotayi_bul(gelen_kenarlar,mesafeler,baslangic,hedef)
                    if rota_mesafesi(cizge,rota,baslangic,hedef)!=mesafe:
                        rota=[]
            if referans is None:
                durum="ERROR"
                ayrinti="NetworkX referansı alınamadı."
            elif mesafeler!=referans:
                durum="FAILED"
                ayrinti="Mesafeler NetworkX ile uyuşmuyor."
            elif mesafe!=math.inf and not rota:
                durum="FAILED"
                ayrinti="Rota doğrulanamadı."
            else:
                durum="PASSED"
        olcumler.append((sure,durum,mesafe,ayrinti))
        if durum=="PASSED":
            basarili_sureler.append(sure)
        elif durum=="ERROR" or genel_durum=="PASSED":
            genel_durum=durum
    ortalama=None
    if genel_durum=="PASSED":
        ortalama=sum(basarili_sureler)/tekrar_sayisi
    return {"durum":genel_durum,"ortalama_ms":ortalama,"rota":rota,
            "mesafe":mesafe,"olcumler":olcumler}

def rota_hesapla(cizge,baslangic,hedef,tekrar_sayisi=1,alternatif_ara=True):
    n=len(cizge)
    if type(baslangic)!=int or not 0<=baslangic<n:
        raise ValueError("Başlangıç düğümü geçersiz.")
    if type(hedef)!=int or not 0<=hedef<n:
        raise ValueError("Hedef düğümü geçersiz.")
    if type(tekrar_sayisi)!=int or tekrar_sayisi<1:
        raise ValueError("Tekrar sayısı en az 1 olmalı.")

    #negatif çevrimi Dijkstradan önce kontorl ediypruz ki bellman gibi değil onlar loopda hata verirler ya da yanlış hesaplarlar
    negatif_kenar_var=any(agirlik<0 for komsular in cizge for _,agirlik in komsular)
    if negatif_kenar_var and Bellman_Ford(cizge,baslangic) is None:
        raise ValueError("Başlangıçtan ulaşılabilen negatif çevrim var.")

    gelen_kenarlar=gelen_kenarlari_bul(cizge)
    referans=None
    referans_m=None
    referans_hatasi=""
    try:
        liste=Kontrol_Dijkstra(cizge,baslangic)
        if (not isinstance(liste,list) or len(liste)!=n or liste[baslangic]!=0
                or any(type(deger) not in (int,float) or not deger>-math.inf for deger in liste)):
            raise ValueError("Referans mesafe listesi geçersiz.")
        referans=liste
        referans_m=liste[hedef]
    except Exception as hata:
        referans_hatasi=str(hata)
    algoritmalar=[("Dizi Dijkstra",Dizi_Dijkstra),("Yığın Dijkstra",Dijkstra_yigin),
                  ("Bellman-Ford",Bellman_Ford)]
    sonuclar={}
    rota=[]
    mesafe=None
    for ad,algoritma in algoritmalar:
        sonuc=algoritmayi_olc(algoritma,cizge,gelen_kenarlar,baslangic,hedef,referans,tekrar_sayisi)
        sonuclar[ad]=sonuc
        if mesafe is None and sonuc["durum"]=="PASSED":
            rota=sonuc["rota"]
            mesafe=sonuc["mesafe"]
    alternatifler=[]
    if alternatif_ara and len(rota)>1 and sonuclar["Yığın Dijkstra"]["durum"]=="PASSED":
        alternatifler=alternatifleri_bul(cizge,rota,baslangic,hedef)
    return {"baslangic":baslangic,"hedef":hedef,"rota":rota,"mesafe":mesafe,
            "referans_m":referans_m,"referans_hatasi":referans_hatasi,
            "alternatifler":alternatifler,"sonuclar":sonuclar}
