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

def algoritmayi_olc(algoritma,cizge,baslangic,beklenen):
    sureler=[]
    durumlar=[]
    basarili=0
    for tekrar in range(1,tekrar_sayisi+1):
        ayrinti=""
        #karşılaştırma ve yazdırma ölçümün dışında
        basla=time.perf_counter()
        try:
            bulunan=algoritma(cizge,baslangic)
        except Exception as hata:
            sure=time.perf_counter()-basla
            durum="ERROR"
            ayrinti=str(hata)
        else:
            sure=time.perf_counter()-basla
            if bulunan==beklenen:
                basarili+=1
                durum="PASSED"
            else:
                durum="FAILED"
        sureler.append(sure)
        durumlar.append(durum)
        print(f"{tekrar}. tekrar: {sure*1000:.3f} ms {durum}",flush=True)
        if ayrinti:
            print(ayrinti,flush=True)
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
    #csvyi doğruladıktan sonra hedefe taşı
    with TemporaryDirectory(dir=dosya_yolu.parent) as gecici_klasor:
        gecici_yol=Path(gecici_klasor)/dosya_yolu.name
        with open(gecici_yol,"w",newline="",encoding="utf-8") as dosya:
            yazici=csv.writer(dosya)
            yazici.writerow(basliklar)
            yazici.writerows(sonuclar)
        with open(gecici_yol,newline="",encoding="utf-8") as dosya:
            okuyucu=csv.reader(dosya)
            if next(okuyucu,None)!=basliklar:
                raise ValueError("csv başlığı geçersiz")
            deneyler=set()
            for satir in okuyucu:
                deney=tuple(satir[:3])
                if len(satir)!=len(basliklar) or deney in deneyler:
                    raise ValueError("CSV satırı eksik veya yinelenmiş")
                deneyler.add(deney)
            if len(deneyler)!=len(sonuclar):
                raise ValueError("satır sayısı farklı")
        gecici_yol.replace(dosya_yolu)

def teorik_deger(ad,dugum_sayisi,kenar_sayisi):
    if ad=="Dizi Dijkstra":
        return dugum_sayisi**2
    if ad=="Yigin Dijkstra":
        return (dugum_sayisi+kenar_sayisi)*math.log2(dugum_sayisi)
    return dugum_sayisi*kenar_sayisi

def ciktilari_kaydet(sonuclar,dosya_adi):
    from grafikler import grafik_ciz,sonuclari_oku

    csv_yolu=Path(dosya_adi)
    hedefler=[csv_yolu.parent/"seyrek.png",csv_yolu.parent/"yogun.png",csv_yolu]
    for hedef in hedefler:
        if hedef.is_dir():
            raise IsADirectoryError(f"çıktı yolu bir klasör: {hedef}")
    #iki grafik de tamamlanana kadar önceki csvyi koru
    with TemporaryDirectory(dir=csv_yolu.parent) as klasor:
        gecici=Path(klasor)
        csv_yaz(sonuclar,gecici/csv_yolu.name)
        grafik_verisi=sonuclari_oku(gecici/csv_yolu.name)
        if len(grafik_verisi)!=len(sonuclar):
            raise ValueError("grafik için geçerli deneyler eksik")
        for tur in ("seyrek","yogun"):
            figur=grafik_ciz(grafik_verisi,tur,gecici/f"{tur}.png",pencere=False)
            figur.clear()
        for hedef in hedefler:
            (gecici/hedef.name).replace(hedef)

def ozeti_hesapla(sonuclar):
    durumlar={"PASSED":0,"FAILED":0,"ERROR":0}
    toplam_sure=0
    tekrar_sonu=5+tekrar_sayisi
    for satir in sonuclar:
        for sure in satir[5:tekrar_sonu]:
            toplam_sure+=sure
        for durum in satir[tekrar_sonu+4:]:
            durumlar[durum]+=1
    return durumlar,toplam_sure

def performansi_olc(dosya_adi="sonuclar.csv"):
    random.seed(2026)
    sonuclar=[]
    grup=0
    for tur,boyutlar,bellman_siniri in cizge_turleri:
        for v in boyutlar:
            grup+=1
            e=4*v if tur=="seyrek" else v*v//4
            tur_adi="seyrek" if tur=="seyrek" else "yoğun"
            if grup>1:
                print()
            print(f"{grup} {tur_adi} graph\nV={v} E={e}",flush=True)
            cizge=cizge_uret(v,e)
            cizgeyi_dogrula(cizge,v,e)
            baslangic=random.randrange(v)
            beklenen=Kontrol_Dijkstra(cizge,baslangic)
            if (not isinstance(beklenen,list) or len(beklenen)!=v or beklenen[baslangic]!=0
                    or any(type(mesafe) not in (int,float) or not mesafe>=0 for mesafe in beklenen)):
                raise ValueError("networkx referans mesafe listesi geçersiz")

            algoritmalar=[("Dizi Dijkstra","dizi dijkstra",Dizi_Dijkstra),
                          ("Yigin Dijkstra","yığın dijkstra",Dijkstra_yigin)]
            if v<=bellman_siniri:
                algoritmalar.append(("Bellman-Ford","bellman-ford",Bellman_Ford))
            for ad,etiket,algoritma in algoritmalar:
                print(f"\n{etiket}",flush=True)
                sureler,basarili,durumlar=algoritmayi_olc(algoritma,cizge,baslangic,beklenen)
                karmasiklik=teorik_deger(ad,v,e)
                ortalama=None
                oran=None
                if basarili==tekrar_sayisi:
                    ortalama=sum(sureler)/tekrar_sayisi
                    oran=ortalama/karmasiklik
                    print(f"ortalama: {ortalama*1000:.3f} ms",flush=True)
                else:
                    print("ortalama: hesaplanmadı",flush=True)
                satir=[ad,tur,v,e,baslangic]+sureler
                satir+=[ortalama,karmasiklik,oran,basarili]+durumlar
                sonuclar.append(satir)
            if v>bellman_siniri:
                print("\nbellman-ford: atlandı",flush=True)

    durumlar,_=ozeti_hesapla(sonuclar)
    if durumlar["PASSED"]==len(sonuclar)*tekrar_sayisi:
        ciktilari_kaydet(sonuclar,dosya_adi)
    return sonuclar

if __name__=="__main__":
    try:
        sonuclar=performansi_olc()
    except KeyboardInterrupt:
        print("\nbenchmark kesildi")
        raise SystemExit(130)
    except Exception as hata:
        print(f"ERROR: {hata}")
        raise SystemExit(2)
    durumlar,toplam_sure=ozeti_hesapla(sonuclar)
    print("\nbenchmark tamamlandı\n")
    print(f"deney sayısı: {len(sonuclar)}\ntekrar sayısı: {tekrar_sayisi}\n"
          f"toplam ölçüm: {sum(durumlar.values())}\n")
    print(f"başarılı: {durumlar['PASSED']}   başarısız: {durumlar['FAILED']}   hata: {durumlar['ERROR']}")
    print(f"toplam algoritma süresi: {toplam_sure:.3f} saniye")
    raise SystemExit(2 if durumlar["ERROR"] else int(durumlar["FAILED"]>0))
