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

def algoritmayi_olc(ad,algoritma,cizge,baslangic,beklenen,cizge_bilgisi,bildir=None):
    sureler=[]
    durumlar=[]
    basarili=0
    for tekrar in range(1,tekrar_sayisi+1):
        #sadece algoritmanın çalışma süresini ölç
        basla=time.perf_counter()
        try:
            bulunan=algoritma(cizge,baslangic)
        except Exception as hata:
            sure=time.perf_counter()-basla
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
        if bildir is None:
            print(f"{ad} | {cizge_bilgisi} | Tekrar {tekrar}/{tekrar_sayisi} | {durum} | {ayrinti}",flush=True)
        else:
            bildir("olcum",{"ad":ad,"cizge":cizge_bilgisi,"tekrar":tekrar,"durum":durum,"ayrinti":ayrinti})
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

def turkce_sayi(deger,basamak=3):
    yazi=f"{deger:,.{basamak}f}".translate(str.maketrans(",.",".,"))
    if "," in yazi:
        yazi=yazi.rstrip("0").rstrip(",")
    return yazi

def bilimsel_oran(deger):
    if deger==0:
        return "0"
    katsayi,us=f"{deger:.5e}".split("e")
    ust_yazi=str(int(us)).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{turkce_sayi(float(katsayi),5)} × 10{ust_yazi}"

def teorik_deger(ad,dugum_sayisi,kenar_sayisi):
    if ad=="Dizi Dijkstra":
        return dugum_sayisi**2
    if ad=="Yigin Dijkstra":
        return (dugum_sayisi+kenar_sayisi)*math.log2(dugum_sayisi)
    return dugum_sayisi*kenar_sayisi

def toplam_olcum_sayisi():
    toplam=0
    for _,dugum_sayilari,bellman_siniri in cizge_turleri:
        for dugum_sayisi in dugum_sayilari:
            toplam+=(3 if dugum_sayisi<=bellman_siniri else 2)*tekrar_sayisi
    return toplam

def ozeti_hesapla(sonuclar,gecen_sure=None,csv_durumu=""):
    durumlar={"PASSED":0,"FAILED":0,"ERROR":0}
    sureler={"Dizi Dijkstra":0,"Yigin Dijkstra":0,"Bellman-Ford":0}
    tekrar_sonu=5+tekrar_sayisi
    for satir in sonuclar:
        sureler[satir[0]]+=sum(sure for sure in satir[5:tekrar_sonu] if sure is not None)
        for durum in satir[tekrar_sonu+4:]:
            durumlar[durum]+=1
    return {"deney":len(sonuclar),"toplam":sum(durumlar.values()),"tekrar":tekrar_sayisi,
            "durumlar":durumlar,"sureler":sureler,"gecen_sure":gecen_sure,"csv":csv_durumu}

def benchmark_ozeti(ozet):
    durumlar=ozet["durumlar"]
    sureler=ozet["sureler"]
    oran=100*durumlar["PASSED"]/ozet["toplam"] if ozet["toplam"] else 0
    gecen_sure="CSV’de kayıtlı değil"
    if ozet["gecen_sure"] is not None:
        gecen_sure=f"{turkce_sayi(ozet['gecen_sure'])} sn"
    return (
        f"Toplam deney: {ozet['deney']}    Toplam çalıştırma: {ozet['toplam']}    Tekrar sayısı: {ozet['tekrar']}\n"
        f"Başarılı: {durumlar['PASSED']}    Başarısız: {durumlar['FAILED']}    "
        f"Çalışma hatası: {durumlar['ERROR']}    Başarı oranı: %{turkce_sayi(oran,2)}\n"
        f"Dizi Dijkstra süresi: {turkce_sayi(sureler['Dizi Dijkstra'])} sn    "
        f"Yığın Dijkstra süresi: {turkce_sayi(sureler['Yigin Dijkstra'])} sn    "
        f"Bellman-Ford süresi: {turkce_sayi(sureler['Bellman-Ford'])} sn\n"
        f"Toplam algoritma süresi: {turkce_sayi(sum(sureler.values()))} sn    "
        f"Toplam geçen süre: {gecen_sure}\n{ozet['csv']}"
    )

def benchmark_cikis_kodu(ozet):
    if ozet["durumlar"]["ERROR"] or ozet.get("csv_hatasi"):
        return 2
    return int(ozet["durumlar"]["FAILED"]>0)

def performansi_olc(dosya_adi="sonuclar.csv",bildir=None):
    #çizge üretimi ve doğrulanmış CSV kaydı dahil toplam süreyi ölç
    basla=time.perf_counter()
    random.seed(2026)
    sonuclar=[]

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
            if (not isinstance(beklenen,list) or len(beklenen)!=dugum_sayisi or beklenen[baslangic]!=0
                    or any(type(mesafe) not in (int,float) or not mesafe>=0 for mesafe in beklenen)):
                raise ValueError("referans mesafe listesi geçersiz")
            tur_adi="Seyrek" if cizge_turu=="seyrek" else "Yoğun"
            cizge_bilgisi=f"{tur_adi} | V={dugum_sayisi} E={kenar_sayisi} | Başlangıç {baslangic}"

            algoritmalar=[
                ("Dizi Dijkstra",Dizi_Dijkstra),
                ("Yigin Dijkstra",Dijkstra_yigin)
            ]
            if dugum_sayisi<=bellman_siniri:
                algoritmalar.append(("Bellman-Ford",Bellman_Ford))
            elif bildir is None:
                print(f"Bellman-Ford | {cizge_bilgisi} | SKIPPED | Düğüm sınırı {bellman_siniri}",flush=True)

            for ad,algoritma in algoritmalar:
                sureler,basarili,durumlar=algoritmayi_olc(ad,algoritma,cizge,baslangic,beklenen,cizge_bilgisi,bildir)
                karmasiklik=teorik_deger(ad,dugum_sayisi,kenar_sayisi)
                ortalama=None
                oran=None
                if basarili==tekrar_sayisi:
                    ortalama=sum(sureler)/len(sureler)
                    oran=ortalama/karmasiklik
                    if bildir is None:
                        print(f"{ad} | Ortalama {turkce_sayi(ortalama,8)} sn | "
                              f"T={turkce_sayi(karmasiklik)} | Süre/T {bilimsel_oran(oran)} sn",flush=True)
                satir=[ad,cizge_turu,dugum_sayisi,kenar_sayisi,baslangic]+sureler
                satir+=[ortalama,karmasiklik,oran,basarili]+durumlar
                sonuclar.append(satir)
    ozet=ozeti_hesapla(sonuclar)
    ozet["csv"]="Ölçümler tamamlanamadı. Önceki CSV korundu."
    if ozet["durumlar"]["PASSED"]==toplam_olcum_sayisi():
        try:
            csv_yaz(sonuclar,dosya_adi)
        except (OSError,ValueError,csv.Error) as hata:
            ozet["csv_hatasi"]=str(hata)
            ozet["csv"]=f"CSV kaydedilemedi. {hata}"
            if bildir is None:
                raise
        else:
            ozet["csv"]=f"Sonuçlar {Path(dosya_adi).name} dosyasına kaydedildi."
    ozet["gecen_sure"]=time.perf_counter()-basla
    if bildir is not None:
        ozet["basla"]=basla
        bildir("ozet",ozet)
    else:
        print(f"\nBENCHMARK SONUÇLARI\n{benchmark_ozeti(ozet)}")
    return sonuclar

if __name__=="__main__":
    try:
        sonuclar=performansi_olc()
    except Exception as hata:
        print(f"Çalışma hatası. Deney tamamlanamadı. {hata}")
        raise SystemExit(2)
    raise SystemExit(benchmark_cikis_kodu(ozeti_hesapla(sonuclar)))
