import csv
import math
import random
import time
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from cizge_uretimi import cizge_uret
from kontrol_algoritmasi import Kontrol_Dijkstra

tekrar_sayisi=7
def cizgeyi_dogrula(cizge,dugum_sayisi,kenar_sayisi):
    if len(cizge)!=dugum_sayisi:
        raise ValueError(f"Beklenen düğüm sayısı {dugum_sayisi}, bulunan {len(cizge)}.")

    bulunan_kenar=0
    for dugum,komsular in enumerate(cizge):
        bulunan_kenar+=len(komsular)
        for komsu,agirlik in komsular:
            if type(agirlik)!=int or agirlik<0:
                raise ValueError(f"{dugum} -> {komsu} kenarının ağırlığı geçersiz ({agirlik}).")
    if bulunan_kenar!=kenar_sayisi:
        raise ValueError(f"Beklenen kenar sayısı {kenar_sayisi}, bulunan {bulunan_kenar}.")

def algoritmayi_olc(ad,algoritma,cizge,baslangic,beklenen,cizge_bilgisi):
    sureler=[]
    durumlar=[]
    basarili=0
    for tekrar in range(1,tekrar_sayisi+1):
        sure=None
        ayrinti=""
        # Sadece algoritma çağrısını ölç.
        baslama=time.perf_counter()
        try:
            bulunan=algoritma(cizge,baslangic)
            sure=time.perf_counter()-baslama
            if bulunan==beklenen:
                basarili+=1
                durum="PASSED"
            else:
                durum="FAILED"
        except Exception as hata:
            if sure is None:
                sure=time.perf_counter()-baslama
            durum="ERROR"
            ayrinti=f" | {type(hata).__name__} {hata}"
        sureler.append(sure)
        durumlar.append(durum)
        print(f"{ad} | {cizge_bilgisi} | Tekrar {tekrar}/{tekrar_sayisi} | {sure:.6f} s | {durum}{ayrinti}",flush=True)
    return sureler,basarili,durumlar

def csv_yaz(sonuclar):
    basliklar=["algoritma","cizge_turu","dugum_sayisi","kenar_sayisi","baslangic"]
    for tekrar in range(1,tekrar_sayisi+1):
        basliklar.append(f"sure_{tekrar}_sn")
    basliklar+=["ortalama_sure_sn","teorik_karmasiklik","sure_karmasiklik_orani","basarili_kontrol"]
    for tekrar in range(1,tekrar_sayisi+1):
        basliklar.append(f"durum_{tekrar}")

    with open("sonuclar.csv","w",newline="",encoding="utf-8") as dosya:
        yazici=csv.writer(dosya)
        yazici.writerow(basliklar)
        yazici.writerows(sonuclar)

def performansi_olc():
    random.seed(2026)
    sonuclar=[]
    durum_sayilari={"PASSED":0,"FAILED":0,"ERROR":0,"SKIPPED":0}
    cizge_hatalari=0
    # Her tür için düğüm sayıları ve Bellman-Ford sınırı.
    cizge_turleri=[
        ("seyrek",[100,500,1000,2000,5000,10000],5000),
        ("yogun",[100,500,1000,2000],1000)
    ]

    for cizge_turu,dugum_sayilari,bellman_siniri in cizge_turleri:
        for dugum_sayisi in dugum_sayilari:
            if cizge_turu=="seyrek":
                kenar_sayisi=4*dugum_sayisi
            else:
                kenar_sayisi=(dugum_sayisi*dugum_sayisi)//4

            # Çizge, başlangıç ve referans tüm tekrarlar için ortak.
            baslangic=None
            asama="Çizge üretimi"
            try:
                cizge=cizge_uret(dugum_sayisi,kenar_sayisi)
                asama="Çizge doğrulama"
                cizgeyi_dogrula(cizge,dugum_sayisi,kenar_sayisi)
                baslangic=random.randrange(dugum_sayisi)
                asama="NetworkX referansı"
                beklenen=Kontrol_Dijkstra(cizge,baslangic)
                if not isinstance(beklenen,list) or len(beklenen)!=dugum_sayisi or beklenen[baslangic]!=0:
                    raise ValueError("Geçersiz referans mesafe listesi.")
                for mesafe in beklenen:
                    if type(mesafe) not in (int,float) or not 0<=mesafe:
                        raise ValueError(f"Geçersiz referans mesafesi ({mesafe}).")
            except Exception as hata:
                beklenen=None
                hata_bilgisi=f"{asama} | {type(hata).__name__} {hata}"
                cizge_hatalari+=1

            cizge_bilgisi=f"{cizge_turu} çizge | V={dugum_sayisi} E={kenar_sayisi}"
            cizge_bilgisi+=f" | Başlangıç {baslangic if baslangic is not None else '-'}"
            if beklenen is None:
                print(f"{cizge_bilgisi} | ERROR | {hata_bilgisi}",flush=True)

            algoritmalar=[
                ("Dizi Dijkstra",Dizi_Dijkstra,dugum_sayisi**2),
                ("Yigin Dijkstra",Dijkstra_yigin,(dugum_sayisi+kenar_sayisi)*math.log2(dugum_sayisi))
            ]
            if dugum_sayisi<=bellman_siniri:
                algoritmalar.append(("Bellman-Ford",Bellman_Ford,dugum_sayisi*kenar_sayisi))
            else:
                print(f"Bellman-Ford | {cizge_bilgisi} | SKIPPED | Düğüm sınırı {bellman_siniri}",flush=True)

            for ad,algoritma,karmasiklik in algoritmalar:
                if beklenen is None:
                    sureler=[None]*tekrar_sayisi
                    durumlar=["SKIPPED"]*tekrar_sayisi
                    basarili=0
                    print(f"{ad} | {cizge_bilgisi} | SKIPPED | Çizge veya referans hazırlanamadı.",flush=True)
                else:
                    sureler,basarili,durumlar=algoritmayi_olc(ad,algoritma,cizge,baslangic,beklenen,cizge_bilgisi)

                ortalama=None
                oran=None
                if basarili==tekrar_sayisi:
                    ortalama=sum(sureler)/len(sureler)
                    oran=ortalama/karmasiklik
                satir=[ad,cizge_turu,dugum_sayisi,kenar_sayisi,baslangic]+sureler
                satir+=[ortalama,karmasiklik,oran,basarili]+durumlar
                sonuclar.append(satir)
                for durum in durumlar:
                    durum_sayilari[durum]+=1

    csv_yaz(sonuclar)
    print(f"sonuclar.csv dosyasına {len(sonuclar)} satır yazıldı.")
    planlanan=len(sonuclar)*tekrar_sayisi
    olculen=planlanan-durum_sayilari["SKIPPED"]
    print(f"Özet | {len(sonuclar)} deney | {olculen}/{planlanan} ölçüm | {cizge_hatalari} çizge/referans hatası")
    for durum,sayi in durum_sayilari.items():
        print(f"{durum} {sayi}")

if __name__=="__main__":
    performansi_olc()
