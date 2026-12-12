import random
import time
from cizge_uretimi import cizge_uret
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from kontrol_algoritmasi import Kontrol_Dijkstra

def algoritmayi_kontrol_et(ad,algoritma,cizge,baslangic,beklenen):
    try:
        bulunan=algoritma(cizge,baslangic)
    except Exception as hata:
        print(f"{ad}: ERROR\n{hata}")
        return "ERROR",None
    if beklenen is None:
        print(f"{ad}: ERROR")
        return "ERROR",bulunan
    if not isinstance(bulunan,list):
        print(f"{ad}: FAILED\nbeklenen: mesafe listesi   bulunan: {type(bulunan).__name__}")
        return "FAILED",bulunan
    if len(bulunan)!=len(beklenen):
        print(f"{ad}: FAILED\nbeklenen: {len(beklenen)} mesafe   bulunan: {len(bulunan)} mesafe")
        return "FAILED",bulunan
    #ilk farklı mesafeyi yazmalıyız
    for beklenen_mesafe,bulunan_mesafe in zip(beklenen,bulunan):
        if type(bulunan_mesafe) not in (int,float):
            print(f"{ad}: FAILED\nbeklenen: {beklenen_mesafe}   bulunan: geçersiz mesafe ({type(bulunan_mesafe).__name__})")
            return "FAILED",bulunan
        if bulunan_mesafe!=beklenen_mesafe:
            print(f"{ad}: FAILED\nbeklenen: {beklenen_mesafe}   bulunan: {bulunan_mesafe}")
            return "FAILED",bulunan
    print(f"{ad}: PASSED")
    return "PASSED",bulunan
def testleri_calistir(test_sayisi=50,tohum=2026):
    basla=time.perf_counter()
    random.seed(tohum)
    boyutlar=[(100,"seyrek"),(500,"seyrek"),(1000,"seyrek"),(2000,"seyrek"),
              (5000,"seyrek"),(100,"yoğun"),(500,"yoğun"),(1000,"yoğun")]
    algoritmalar=(("dizi dijkstra",Dizi_Dijkstra),("yığın dijkstra",Dijkstra_yigin),
                  ("bellman-ford",Bellman_Ford))
    basarilar=[0,0,0]
    cikis_kodu=0
    for i in range(test_sayisi):
        v,tur=boyutlar[i%len(boyutlar)]
        e=4*v if tur=="seyrek" else v*v//4
        cizge=cizge_uret(v,e)
        baslangic=random.randrange(v)
        if i>0:
            print()
        print(f"{i+1} {tur} graph\n")
        try:
            beklenen=Kontrol_Dijkstra(cizge,baslangic)
            if (not isinstance(beklenen,list) or len(beklenen)!=v or beklenen[baslangic]!=0
                    or any(type(mesafe) not in (int,float) or not mesafe>=0 for mesafe in beklenen)):
                raise ValueError("geçersiz mesafe listesi")
        except Exception as hata:
            print(f"networkx: ERROR\n{hata}")
            beklenen=None
        sonuclar=[]
        for sira,(ad,algoritma) in enumerate(algoritmalar):
            durum,bulunan=algoritmayi_kontrol_et(ad,algoritma,cizge,baslangic,beklenen)
            sonuclar.append(bulunan)
            if durum=="PASSED":
                basarilar[sira]+=1
            elif durum=="ERROR":
                cikis_kodu=2
            elif cikis_kodu==0:
                cikis_kodu=1
        dizi,yigin,bellman=sonuclar
        if beklenen is not None and isinstance(dizi,list) and dizi==yigin==bellman and dizi!=beklenen:
            print("eyvah eyvah üç algoritma aynı sonucu verdi ancak networkx sonucu farklı en kötü sonuç")
    sure=time.perf_counter()-basla
    toplam=test_sayisi*len(algoritmalar)
    basarili=sum(basarilar)
    oran=100*basarili/toplam if toplam else 0
    print("\ntestler tamamlandı\n")
    for (ad,_),sayi in zip(algoritmalar,basarilar):
        print(f"{ad}: {sayi}/{test_sayisi}")
    print(f"\ntoplam: {basarili}/{toplam}")
    print(f"doğruluk oranı:%{oran:.2f}".rstrip("0").rstrip("."))
    print(f"toplam işlem süremiz:{sure:.2f} saniye")
    return cikis_kodu

if __name__=="__main__":
    try:
        sonuc=testleri_calistir()
    except Exception as hata:
        print(f"ERROR: {hata}")
        raise SystemExit(2)
    raise SystemExit(sonuc)
