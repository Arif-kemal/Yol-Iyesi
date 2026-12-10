import csv
import math
import random
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from cizge_uretimi import cizge_uret
from kontrol_algoritmasi import Kontrol_Dijkstra

tekrar_sayisi=7
cizge_turleri=[
    ("seyrek",[100,500,1000,2000,5000,10000],5000),
    ("yogun",[100,500,1000,2000],1000)
]

def cizgeyi_dogrula(cizge,dugum_sayisi,kenar_sayisi):
    if len(cizge)!=dugum_sayisi:
        raise ValueError(f"düğüm sayısı {dugum_sayisi}, bulunan {len(cizge)}.")

    bulunan_kenar=0
    for dugum,komsular in enumerate(cizge):
        bulunan_kenar+=len(komsular)
        for komsu,agirlik in komsular:
            if type(agirlik)!=int or agirlik<0:
                raise ValueError(f"{dugum}->{komsu} kenarının ağırlığı geçersiz ({agirlik}).")
    if bulunan_kenar!=kenar_sayisi:
        raise ValueError(f"kenar sayısı {kenar_sayisi}, bulunan {bulunan_kenar}.")

def algoritmayi_olc(ad,algoritma,cizge,baslangic,beklenen,cizge_bilgisi):
    sureler=[]
    durumlar=[]
    basarili=0
    for tekrar in range(1,tekrar_sayisi+1):
        #sadece algoritmanın çalışma süresini ölç
        basla=time.perf_counter()
        try:
            bulunan=algoritma(cizge,baslangic)
        except Exception as hata:
            sure=None
            durum="ERROR"
            ayrinti=f"algoritma hatası ({type(hata).__name__}) {hata}"
        else:
            sure=time.perf_counter()-basla
            if bulunan==beklenen:
                basarili+=1
                durum="PASSED"
            else:
                durum="FAILED"
            ayrinti=f"{sure:.6f} sn"
        sureler.append(sure)
        durumlar.append(durum)
        print(f"{ad} | {cizge_bilgisi} | Tekrar {tekrar}/{tekrar_sayisi} | {durum} | {ayrinti}",flush=True)
    return sureler,basarili,durumlar

def csv_yaz(sonuclar,dosya_adi="sonuclar.csv"):
    if not sonuclar:
        raise ValueError("kaydedilecek deney sonucu yok.")
    basliklar=["algoritma","cizge_turu","dugum_sayisi","kenar_sayisi","baslangic"]
    for tekrar in range(1,tekrar_sayisi+1):
        basliklar.append(f"sure_{tekrar}_sn")
    basliklar+=["ortalama_sure_sn","teorik_karmasiklik","sure_karmasiklik_orani","basarili_kontrol"]
    for tekrar in range(1,tekrar_sayisi+1):
        basliklar.append(f"durum_{tekrar}")

    dosya_yolu=Path(dosya_adi)
    #cvs ye doğruladıktan sınra gönderelim
    with TemporaryDirectory(dir=dosya_yolu.parent) as gecici_klasor:
        gecici_yol=Path(gecici_klasor)/dosya_yolu.name
        with open(gecici_yol,"w",newline="",encoding="utf-8") as dosya:
            yazici=csv.writer(dosya)
            yazici.writerow(basliklar)
            yazici.writerows(sonuclar)
        with open(gecici_yol,newline="",encoding="utf-8") as dosya:
            okuyucu=csv.reader(dosya)
            if next(okuyucu,None)!=basliklar:
                raise ValueError("abugik gubidik bir hata var")
            deneyler=set()
            for satir in okuyucu:
                deney=tuple(satir[:3])
                if len(satir)!=len(basliklar) or deney in deneyler:
                    raise ValueError("CSV satırı eksik veya yinelenmiş")
                deneyler.add(deney)
            if len(deneyler)!=len(sonuclar):
                raise ValueError("satır sayısı farklı")
        gecici_yol.replace(dosya_yolu)

def performansi_olc(dosya_adi="sonuclar.csv"):
    random.seed(2026)
    sonuclar=[]
    durum_sayilari={"PASSED":0,"FAILED":0,"ERROR":0}

    for cizge_turu,dugum_sayilari,bellman_siniri in cizge_turleri:
        for dugum_sayisi in dugum_sayilari:
            if cizge_turu=="seyrek":
                kenar_sayisi=4*dugum_sayisi
            else:
                kenar_sayisi=(dugum_sayisi*dugum_sayisi)//4
            cizge=cizge_uret(dugum_sayisi,kenar_sayisi)
            cizgeyi_dogrula(cizge,dugum_sayisi,kenar_sayisi)
            baslangic=random.randrange(dugum_sayisi)
            beklenen=Kontrol_Dijkstra(cizge,baslangic)
            if not isinstance(beklenen,list) or len(beklenen)!=dugum_sayisi or beklenen[baslangic]!=0:
                raise ValueError("referans mesafe listesi geçersiz")
            cizge_bilgisi=f"{cizge_turu} | V={dugum_sayisi} E={kenar_sayisi} | Başlangıç {baslangic}"

            algoritmalar=[
                ("Dizi Dijkstra",Dizi_Dijkstra),
                ("Yigin Dijkstra",Dijkstra_yigin)
            ]
            if dugum_sayisi<=bellman_siniri:
                algoritmalar.append(("Bellman-Ford",Bellman_Ford))
            else:
                print(f"Bellman-Ford | {cizge_bilgisi} | SKIPPED | Düğüm sınırı {bellman_siniri}",flush=True)

            for ad,algoritma in algoritmalar:
                sureler,basarili,durumlar=algoritmayi_olc(ad,algoritma,cizge,baslangic,beklenen,cizge_bilgisi)
                if ad=="Dizi Dijkstra":
                    karmasiklik=dugum_sayisi**2
                elif ad=="Yigin Dijkstra":
                    karmasiklik=(dugum_sayisi+kenar_sayisi)*math.log2(dugum_sayisi)
                else:
                    karmasiklik=dugum_sayisi*kenar_sayisi
                ortalama=None
                oran=None
                if basarili==tekrar_sayisi:
                    ortalama=sum(sureler)/len(sureler)
                    oran=ortalama/karmasiklik
                    print(f"{ad} | Ortalama {ortalama:.6f} sn | T={karmasiklik:.6g} | Süre/T {oran:.6g} sn",flush=True)
                satir=[ad,cizge_turu,dugum_sayisi,kenar_sayisi,baslangic]+sureler
                satir+=[ortalama,karmasiklik,oran,basarili]+durumlar
                sonuclar.append(satir)
                for durum in durumlar:
                    durum_sayilari[durum]+=1

    planlanan=len(sonuclar)*tekrar_sayisi
    print(f"Özet | {len(sonuclar)} deney | {planlanan} algoritma çalıştırması")
    for durum,sayi in durum_sayilari.items():
        print(f"{durum} {sayi}")
    if durum_sayilari["PASSED"]==planlanan:
        csv_yaz(sonuclar,dosya_adi)
        print(f"{dosya_adi} dosyasına {len(sonuclar)} satır yazıldı")
    else:
        print("başarısız ölçümler var ")
    return sonuclar
if __name__=="__main__":
    try:
        performansi_olc()
    except (OSError,ValueError,csv.Error) as hata:
        raise SystemExit(f"deney tamamlanamadı{hata}")
