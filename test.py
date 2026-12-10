import random
import time
from cizge_uretimi import cizge_uret
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from kontrol_algoritmasi import Kontrol_Dijkstra

algoritma_adlari=("Dizi Dijkstra","Yığın Dijkstra","Bellman-Ford")

def mesafeler_gecerli(mesafeler,dugum_sayisi,baslangic):
    if not isinstance(mesafeler,list) or len(mesafeler)!=dugum_sayisi:
        return False
    return mesafeler[baslangic]==0 and all(
        type(mesafe) in (int,float) and mesafe>=0 for mesafe in mesafeler
    )

def algoritma_sonucu(algoritma,cizge,baslangic,beklenen):
    try:
        bulunan=algoritma(cizge,baslangic)
    except Exception as hata:
        return {"durum":"ERROR","mesafeler":[],"ayrinti":f"{type(hata).__name__} {hata}"}
    if beklenen is None:
        durum="ERROR"
        ayrinti="NetworkX referansı geçersiz veya alınamadı."
    elif not mesafeler_gecerli(bulunan,len(cizge),baslangic):
        durum="FAILED"
        ayrinti="Geçersiz mesafe listesi."
    elif bulunan!=beklenen:
        durum="FAILED"
        ayrinti="Mesafeler NetworkX referansından farklı."
    else:
        durum="PASSED"
        ayrinti=""
    if not isinstance(bulunan,list):
        bulunan=[]
    elif durum!="PASSED":
        bulunan=[deger if type(deger) in (int,float) else "Geçersiz değer" for deger in bulunan]
    return {"durum":durum,"mesafeler":bulunan,"ayrinti":ayrinti}

def dogruluk_ozeti(sonuc):
    toplam=sonuc["toplam"]
    oran=100*sonuc["tumu"]/toplam if toplam else 0
    return (
        f"Toplam test: {toplam}\n"
        f"Dizi Dijkstra: {sonuc['dizi']}/{toplam}\n"
        f"Yığın Dijkstra: {sonuc['yigin']}/{toplam}\n"
        f"Bellman-Ford: {sonuc['bellman']}/{toplam}\n"
        f"Tüm algoritmaların başarılı olduğu testler: {sonuc['tumu']}/{toplam}\n"
        f"Başarı oranı: %{oran:g}\n"
        f"Toplam geçen süre: {sonuc['sure']:.3f} sn"
    )

def testleri_calistir(test_sayisi=50,tohum=2026,bildir=None):
    basla=time.perf_counter()
    random.seed(tohum)
    cizge_boyutlari=[(100,"seyrek"),(500,"seyrek"),(1000,"seyrek"),(2000,"seyrek"),(5000,"seyrek"),
                     (100,"yogun"),(500,"yogun"),(1000,"yogun")]
    algoritmalar=(Dizi_Dijkstra,Dijkstra_yigin,Bellman_Ford)
    basarilar=[0,0,0]
    tumu_basarili=0
    cikis_kodu=0

    for i in range(test_sayisi):
        dugum_sayisi,cizge_turu=cizge_boyutlari[i%len(cizge_boyutlari)]
        if cizge_turu=="seyrek":
            kenar_sayisi=4*dugum_sayisi
        else:
            kenar_sayisi=(dugum_sayisi*dugum_sayisi)//4
        cizge=cizge_uret(dugum_sayisi,kenar_sayisi)
        baslangic=random.randrange(dugum_sayisi)
        referans_hatasi=""
        try:
            beklenen=Kontrol_Dijkstra(cizge,baslangic)
            if not mesafeler_gecerli(beklenen,dugum_sayisi,baslangic):
                raise ValueError("Geçersiz mesafe listesi.")
        except Exception as hata:
            beklenen=None
            referans_hatasi=f"NetworkX referansı alınamadı. {hata}"

        #bir algoritmanın hatası diğerlerini etkilemesin
        sonuclar=[]
        for sira,algoritma in enumerate(algoritmalar):
            sonuc=algoritma_sonucu(algoritma,cizge,baslangic,beklenen)
            sonuclar.append(sonuc)
            if sonuc["durum"]=="PASSED":
                basarilar[sira]+=1
            elif sonuc["durum"]=="ERROR":
                cikis_kodu=2
            elif cikis_kodu==0:
                cikis_kodu=1

        if all(sonuc["durum"]=="PASSED" for sonuc in sonuclar):
            tumu_basarili+=1
        uyari=referans_hatasi
        dizi,yigin,bellman=sonuclar
        if beklenen is not None and len(dizi["mesafeler"])==dugum_sayisi:
            if dizi["mesafeler"]==yigin["mesafeler"]==bellman["mesafeler"] and dizi["mesafeler"]!=beklenen:
                uyari="Üç algoritma aynı sonucu buldu ancak NetworkX referansı farklı."

        if bildir is not None:
            bildir("test",{"no":i+1,"tur":cizge_turu,"v":dugum_sayisi,"e":kenar_sayisi,
                           "baslangic":baslangic,"beklenen":beklenen,"sonuclar":sonuclar,"uyari":uyari})
        else:
            tur_adi="Seyrek" if cizge_turu=="seyrek" else "Yoğun"
            print(f"Test {i+1} | {tur_adi} | {dugum_sayisi} düğüm, {kenar_sayisi} kenar | Başlangıç {baslangic}")
            for ad,sonuc in zip(algoritma_adlari,sonuclar):
                print(f"{ad}: {sonuc['durum']} {sonuc['ayrinti']}".rstrip())
            if uyari:
                print(uyari)

    sonuc={"dizi":basarilar[0],"yigin":basarilar[1],"bellman":basarilar[2],
           "tumu":tumu_basarili,"toplam":test_sayisi,"tohum":tohum,
           "sure":time.perf_counter()-basla,"cikis_kodu":cikis_kodu}
    if bildir is not None:
        bildir("ozet",sonuc)
    else:
        print(f"\n{dogruluk_ozeti(sonuc)}")
    return sonuc
if __name__=="__main__":
    try:
        sonuc=testleri_calistir()
    except Exception as hata:
        print(f"Çalışma hatası. {hata}")
        raise SystemExit(2)
    raise SystemExit(sonuc["cikis_kodu"])
