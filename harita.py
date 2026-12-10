import csv
import json
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from rota import rota_hesapla
bursa_tekrar_sayisi=7
ornek_ciftler=((2035,1420),(1993,2338),(254,2395))
#burdaki kodların çoğunluğu önceki kodlar+githubdaki movit yada opensreetmapdeki örenkleri AI ile bize uygun hale getirerek kodladım
def mesafe_hesapla(konum1,konum2):#burdaki hesaplamalar mesela direkt repodaki işlemleri çektim
    enlem1,boylam1=konum1
    enlem2,boylam2=konum2
    #trigonometrik işlemler için açıları radyana çeviriyor
    enlem1=math.radians(enlem1)
    enlem2=math.radians(enlem2)
    boylam1=math.radians(boylam1)
    boylam2=math.radians(boylam2)
    enlem_farki=enlem2-enlem1
    boylam_farki=boylam2-boylam1
    a=math.sin(enlem_farki/2)**2
    a+=math.cos(enlem1)*math.cos(enlem2)*math.sin(boylam_farki/2)**2
    merkez_acisi=2*math.asin(math.sqrt(min(1,a)))
    #yarıçap metre olduğu için yay uzunluğu da metredir
    dunya_yaricapi=6371000#yaklaşık hesaplama bile yapmışlar garip insanlar
    mesafe=dunya_yaricapi*merkez_acisi
    return max(1,round(mesafe))

def harita_yukle(dosya_adi="Bursa/bursa.json"):
    with open(dosya_adi,encoding="utf-8") as dosya:
        veri=json.load(dosya)
    dugumler={}
    yollar=[]
    for eleman in veri["elements"]:
        if eleman["type"]=="node":
            dugumler[eleman["id"]]=(eleman["lat"],eleman["lon"])
        elif eleman["type"]=="way":
            yollar.append(eleman)
    #OSM kimliği koordinatın listedeki sırasına karşılık oluşturuldu
    indeksler={}
    konumlar=[]
    for kimlik,konum in dugumler.items():
        indeksler[kimlik]=len(konumlar)
        konumlar.append(konum)
    #her komşu için en kısa bağlantıyı sakla
    kenarlar=[{} for _ in konumlar]
    for yol in yollar:
        etiketler=yol.get("tags",{})
        if "highway" not in etiketler:
            continue
        #Aaçık yön etiketi önceliklidir
        yon=etiketler.get("oneway")
        if yon is None and (etiketler.get("junction")=="roundabout" or etiketler["highway"]=="motorway"):#ne yazıkki bu kısımları doğrudan repo+aı
            yon="yes"
        tek_yon=yon in ("yes","true","1","-1")
        noktalar=yol["nodes"]
        for i in range(len(noktalar)-1):
            dugum=indeksler.get(noktalar[i])
            komsu=indeksler.get(noktalar[i+1])
            if dugum is None or komsu is None or dugum==komsu:
                continue
            if yon=="-1":
                dugum,komsu=komsu,dugum
            agirlik=mesafe_hesapla(konumlar[dugum],konumlar[komsu])
            kenarlar[dugum][komsu]=min(agirlik,kenarlar[dugum].get(komsu,agirlik))
            if not tek_yon:
                kenarlar[komsu][dugum]=min(agirlik,kenarlar[komsu].get(dugum,agirlik))
    cizge=[]
    for komsular in kenarlar:
        cizge.append(list(komsular.items()))
    return cizge,konumlar

def deneyleri_yazdir(cizge,konumlar,deneyler):
    durum_sayilari={"PASSED":0,"FAILED":0,"ERROR":0}
    print("Düğüm sayısı =",len(cizge))
    print("Yönlü kenar sayısı =",sum(len(komsular) for komsular in cizge))
    for i,deney in enumerate(deneyler,1):
        baslangic,hedef=deney["baslangic"],deney["hedef"]
        print(f"\nRota {i} | {baslangic}->{hedef}")
        print(f"Başlangıç {konumlar[baslangic]} | Hedef {konumlar[hedef]}")
        if deney["referans_hatasi"]:
            print(f"NetworkX | ERROR | {deney['referans_hatasi']}")
        for ad,sonuc in deney["sonuclar"].items():
            mesafe=sonuc["mesafe"]
            if mesafe==math.inf:
                mesafe_yazisi="ulaşılamıyor"
            elif mesafe is None:
                mesafe_yazisi="-"
            else:
                mesafe_yazisi=f"{mesafe} m"
            ortalama=sonuc["ortalama_ms"]
            sure_yazisi="-"
            if ortalama is not None:
                sure_yazisi=f"{ortalama:.3f} ms"
            print(f"{ad} | {sonuc['durum']} | {mesafe_yazisi} | Ortalama {sure_yazisi}")

            ayrinti=""
            for _,durum,_,aciklama in sonuc["olcumler"]:
                durum_sayilari[durum]+=1
                if not ayrinti:
                    ayrinti=aciklama
            if ayrinti:
                print(ayrinti)
        for sira,(_,uzunluk) in enumerate(deney["alternatifler"],1):
            print(f"Alternatif {sira} | {uzunluk} m")
        if not deney["alternatifler"]:
            print("denemelerde alternatif bulamadık")
    olcum_sayisi=sum(durum_sayilari.values())
    print(f"\n{len(deneyler)} rota, {olcum_sayisi} ölçüm | PASSED {durum_sayilari['PASSED']} | "
          f"FAILED {durum_sayilari['FAILED']} | ERROR {durum_sayilari['ERROR']}")
def deneyleri_yap(cizge,konumlar,ciftler=None,yazdir=True):
    if ciftler is None:
        ciftler=ornek_ciftler
    deneyler=[]
    for baslangic,hedef in ciftler:
        deney=rota_hesapla(cizge,baslangic,hedef,bursa_tekrar_sayisi)
        deneyler.append(deney)
    if yazdir:
        deneyleri_yazdir(cizge,konumlar,deneyler)
    return deneyler

def csv_yaz(deneyler,konumlar,dosya_adi="Bursa/rota_sonuclari.csv"):
    if not deneyler:
        return False
    baslik=["rota","baslangic","hedef","baslangic_enlem","baslangic_boylam",
            "hedef_enlem","hedef_boylam","algoritma","tekrar","sure_ms","durum",
            "mesafe_m","referans_m","algoritma_durumu","ortalama_ms",
            "alternatif_1_m","alternatif_2_m","ayrinti"]
    satirlar=[]
    for i,deney in enumerate(deneyler,1):
        baslangic,hedef=deney["baslangic"],deney["hedef"]
        baslangic_enlem,baslangic_boylam=konumlar[baslangic]
        hedef_enlem,hedef_boylam=konumlar[hedef]
        alternatifler=[uzunluk for _,uzunluk in deney["alternatifler"]]
        while len(alternatifler)<2:
            alternatifler.append(None)
        if len(deney["sonuclar"])!=3:
            return False
        for ad,sonuc in deney["sonuclar"].items():
            olcumler=sonuc["olcumler"]
            if sonuc["durum"]!="PASSED" or len(olcumler)!=bursa_tekrar_sayisi:
                return False
            for tekrar,(sure,durum,mesafe,ayrinti) in enumerate(olcumler,1):
                if durum!="PASSED":
                    return False
                satirlar.append([i,baslangic,hedef,baslangic_enlem,baslangic_boylam,
                                 hedef_enlem,hedef_boylam,ad,tekrar,sure,durum,mesafe,
                                 deney["referans_m"],sonuc["durum"],sonuc["ortalama_ms"],
                                 alternatifler[0],alternatifler[1],ayrinti])
    hedef_dosya=Path(dosya_adi)
    #geçici csvyi önce doğrulup daha sonra asıl csvnin üzerine yazıyoruz
    with TemporaryDirectory(dir=hedef_dosya.parent) as klasor:
        gecici_dosya=Path(klasor)/hedef_dosya.name
        with open(gecici_dosya,"w",newline="",encoding="utf-8") as dosya:
            yazici=csv.writer(dosya)
            yazici.writerow(baslik)
            yazici.writerows(satirlar)
        with open(gecici_dosya,newline="",encoding="utf-8") as dosya:
            yazilanlar=list(csv.reader(dosya))
        if len(yazilanlar)!=len(satirlar)+1 or yazilanlar[0]!=baslik:
            raise ValueError("Rota CSV dosyası eksik.")
        for satir in yazilanlar[1:]:
            if len(satir)!=len(baslik):
                raise ValueError("Rota CSV satırı geçersiz.")
        gecici_dosya.replace(hedef_dosya)
    return True
if __name__=="__main__":
    argumanlar=sys.argv[1:]
    if argumanlar and argumanlar!=["--rapor"]:
        raise SystemExit("kullanım: python3 harita.py [--rapor]")
    klasor=Path(__file__).resolve().parent/"Bursa"
    try:
        cizge,konumlar=harita_yukle(klasor/"bursa.json")
        if argumanlar:
            import matplotlib
            from bursa_grafikleri import grafikleri_ciz

            matplotlib.use("Agg")
            deneyler=deneyleri_yap(cizge,konumlar)
            if not csv_yaz(deneyler,konumlar,klasor/"rota_sonuclari.csv"):
                raise SystemExit("rota deneyleri başarısız, önceki csv korundu")
            grafikleri_ciz(cizge,konumlar,deneyler,klasor,goster=False)
        else:
            from arayuz.bursa_ekrani import uygulamayi_baslat
            uygulamayi_baslat(cizge,konumlar,ornek_ciftler,mesafe_hesapla)
    except (OSError,ValueError,KeyError,TypeError) as hata:
        raise SystemExit(f"ERROR: {hata}") from hata
