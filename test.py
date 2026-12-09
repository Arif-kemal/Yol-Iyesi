import random
from cizge_uretimi import cizge_uret
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from kontrol_algoritmasi import Kontrol_Dijkstra

def kontrol_et(ad,beklenen,bulunan):
    if isinstance(bulunan,Exception):
        print(f"{ad}: ERROR | {type(bulunan).__name__} {bulunan}")
        return False
    if not isinstance(beklenen,list):
        print(f"{ad}: ERROR | hatalı networkx dizisi")
        return False
    if not isinstance(bulunan,list):
        print(f"{ad}: FAILED | hatalı mesafe dizisi({type(bulunan).__name__}).")
        return False
    if len(bulunan)!=len(beklenen):
        print(f"{ad}: FAILED | liste uzunluğumuz{len(beklenen)}, bulunan {len(bulunan)}.")
        return False

    fark_sayisi=0
    for dugum,mesafe in enumerate(bulunan):
        gecersiz=type(mesafe) not in (int,float) or not mesafe>=0
        if gecersiz or mesafe!=beklenen[dugum]:
            if fark_sayisi==0:
                print(f"{ad}: FAILED")
            if fark_sayisi<10:
                if gecersiz:
                    mesafe="geçersiz mesafe"
                print(f"düğüm {dugum} | beklediğimiz: {beklenen[dugum]} | çıkan {mesafe}")
            fark_sayisi+=1

    if fark_sayisi==0:
        print(f"{ad}: PASSED")
        return True
    if fark_sayisi>10:
        print(f"{fark_sayisi-10} farklı düğüm daha var.")
    return False

def testleri_calistir(test_sayisi=50,tohum=2026):
    random.seed(tohum)
    cizge_boyutlari=[(100,"seyrek"),(500,"seyrek"),(1000,"seyrek"),(2000,"seyrek"),(5000,"seyrek"),
                     (100,"yogun"),(500,"yogun"),(1000,"yogun")]
    dizi_basarili=0
    yigin_basarili=0
    bellman_basarili=0
    tumu_basarili=0

    for i in range(test_sayisi):
        dugum_sayisi,cizge_turu=cizge_boyutlari[i%len(cizge_boyutlari)]
        if cizge_turu=="seyrek":
            kenar_sayisi=4*dugum_sayisi
        else:
            kenar_sayisi=(dugum_sayisi*dugum_sayisi)//4
        cizge=cizge_uret(dugum_sayisi,kenar_sayisi)
        baslangic=random.randrange(dugum_sayisi)
        beklenen=Kontrol_Dijkstra(cizge,baslangic)
        print(f"Test {i+1}")

        #bir algoritmanın hatası diğerlerini etkilememeis için
        try:
            dizi=Dizi_Dijkstra(cizge,baslangic)
        except Exception as hata:
            dizi=hata
        try:
            yigin=Dijkstra_yigin(cizge,baslangic)
        except Exception as hata:
            yigin=hata
        try:
            bellman=Bellman_Ford(cizge,baslangic)
        except Exception as hata:
            bellman=hata

        dizi_dogru=kontrol_et("dizi dijkstra",beklenen,dizi)
        yigin_dogru=kontrol_et("yığın dijkstra",beklenen,yigin)
        bellman_dogru=kontrol_et("bellman-ford",beklenen,bellman)
        if dizi_dogru:
            dizi_basarili+=1
        if yigin_dogru:
            yigin_basarili+=1
        if bellman_dogru:
            bellman_basarili+=1
        if dizi_dogru and yigin_dogru and bellman_dogru:
            tumu_basarili+=1
        else:
            print(f"Test {i+1} | {cizge_turu} | {dugum_sayisi} düğüm, {kenar_sayisi} kenar | "
                  f"başlangıç {baslangic} | Tohum {tohum}")
            if isinstance(dizi,list) and isinstance(yigin,list) and isinstance(bellman,list):
                if dizi==yigin==bellman and dizi!=beklenen:
                    print("üç algoritma aynı sonucu buldu ancak referans farklı.")

    print(f"\ndizi dijkstra: {dizi_basarili}/{test_sayisi}")
    print(f"yığın dijkstra: {yigin_basarili}/{test_sayisi}")
    print(f"bellman-ford: {bellman_basarili}/{test_sayisi}")
    print(f"tüm algoritmaların başarılı olduğu testler{tumu_basarili}/{test_sayisi}")
    return {"dizi":dizi_basarili,"yigin":yigin_basarili,"bellman":bellman_basarili,
            "tumu":tumu_basarili,"toplam":test_sayisi,"tohum":tohum}

if __name__=="__main__":
    testleri_calistir()
