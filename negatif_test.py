from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford

def mesafeleri_yaz(mesafeler):
    if not isinstance(mesafeler,list):
        return "Geçersiz mesafe listesi"
    return "["+", ".join("∞" if deger==sonsuz else str(deger) for deger in mesafeler)+"]"

def sonucu_kontrol_et(algoritma,cizge,baslangic,beklenen,cevrim_bekleniyor=False):
    try:
        sonuc=algoritma(cizge,baslangic)
    except Exception as hata:
        return ("ERROR",f"Algoritma hatası. {hata}")
    if cevrim_bekleniyor:
        if sonuc is None:
            return ("PASSED","Negatif çevrim tespit edildi")
        return ("FAILED","Negatif çevrim tespit edilemedi")
    if sonuc==beklenen:
        return ("PASSED",mesafeleri_yaz(sonuc))
    return ("FAILED",mesafeleri_yaz(sonuc))

sonsuz=float("inf")
negatif_kenar_testleri=[
    #1'e uzaklık -2, 2'ye 0->1->2 ile -2+3=1.
    ([[(1,-2),(2,4)],[(2,3)],[]],0,[0,-2,1]),
    #2'ye 4, oradan 1'e 4-5=-1 ve 3'e -1+2=1.
    ([[(1,1),(2,4)],[(3,2)],[(1,-5)],[]],0,[0,-1,4,1]),
    #Çevrim 4-2+1=3. 2'ye 4-2=2, 3'e 2+3=5, 4'e yol yok.
    ([[(1,4)],[(2,-2)],[(0,1),(3,3)],[],[]],0,[0,4,2,5,sonsuz]),
    #3'ten 1'e 3, oradan 0'a 3-2=1 ve 2'ye 3+4=7. Çevrim -2+2=0.
    ([[(1,2)],[(0,-2),(2,4)],[],[(1,3),(2,9)],[]],3,[1,3,7,0,sonsuz]),
    #1'e 2, 2'ye 2+1=3. Negatif kenarın olduğu 3 ve 4'e yol yok.
    ([[(1,2),(2,5)],[(2,1)],[],[(4,-4)],[]],0,[0,2,3,sonsuz,sonsuz])
]
negatif_cevrim_testleri=[
    #0->1->0, toplam -4+1=-3.
    ([[(1,-4)],[(0,1)]],0),
    #0->1->0, toplam 2-3=-1.
    ([[(1,2)],[(0,-3)]],0),
    #1->2->0->1, toplam 1-3+1=-1.
    ([[(1,1)],[(2,1)],[(0,-3)]],1),
    #0'dan 1'e ulaşılır. 1->2->1, toplam 2-3=-1.
    ([[(1,4)],[(2,2)],[(1,-3),(3,1)],[]],0),
    #1'den 2'ye ulaşılır. 2->3->2, toplam -5+1=-4.
    ([[(1,1)],[(0,-1),(2,2)],[(3,-5)],[(2,1)],[]],1)
]
dijkstra_uyarisi="dijkstra negatif ağırlıklı kenar içeren çizgelerde doğru sonucu garanti edemeyiz"
dizi_aciklamasi="dizi tabanlı dijkstra daha önce işlediği düğümü tekrar işlemediği için yanlış sonuç üretti"
def negatif_ozeti(sonuc):
    kenar=sonuc["kenar_toplam"]
    return (
        f"Negatif kenar testleri\n"
        f"Dizi Dijkstra: {sonuc['dizi']}/{kenar}\n"
        f"Yığın Dijkstra: {sonuc['yigin']}/{kenar}\n"
        f"Bellman-Ford: {sonuc['bellman']}/{kenar}\n\n"
        f"Negatif çevrim testleri\n"
        f"Bellman-Ford: {sonuc['cevrim']}/{sonuc['cevrim_toplam']}\n"
        f"Beklenen algoritma sınırlamaları: {sonuc['sinirlamalar']}\n"
        f"Beklenmeyen hatalar: {sonuc['beklenmeyen']}"
    )

def negatif_satiri_yaz(satir):
    print(f"{satir['tur']} {satir['no']} | {satir['ad']} | Başlangıç {satir['baslangic']}")
    print(f"Beklenen: {satir['beklenen']} | Bulunan: {satir['bulunan']} | Durum: {satir['durum']}")
    if satir["aciklama"]:
        print(satir["aciklama"])

def negatif_testleri_calistir(bildir=None):
    algoritmalar=(("Dizi Dijkstra",Dizi_Dijkstra),("Yığın Dijkstra",Dijkstra_yigin),("Bellman-Ford",Bellman_Ford))
    basarilar=[0,0,0]
    sinirlamalar=0
    beklenmeyen=0
    cikis_kodu=0
    cevrim_basarili=0
    if bildir is None:
        print(dijkstra_uyarisi)

    for i,(cizge,baslangic,beklenen) in enumerate(negatif_kenar_testleri,1):
        for sira,(ad,algoritma) in enumerate(algoritmalar):
            durum,bulunan=sonucu_kontrol_et(algoritma,cizge,baslangic,beklenen)
            aciklama=""
            if durum=="PASSED":
                basarilar[sira]+=1
            elif i==2 and sira==0 and durum=="FAILED" and bulunan==mesafeleri_yaz([0,-1,4,3]):
                sinirlamalar+=1
                aciklama=f"beklediğimiz algoritma sınırlaması {dizi_aciklamasi}"
            else:
                beklenmeyen+=1
                cikis_kodu=max(cikis_kodu,2 if durum=="ERROR" else 1)

            satir={"tur":"Negatif kenar","no":i,"ad":ad,"baslangic":baslangic,
                   "beklenen":mesafeleri_yaz(beklenen),"bulunan":bulunan,"durum":durum,"aciklama":aciklama}
            if bildir is None:
                negatif_satiri_yaz(satir)
            else:
                bildir("negatif",satir)

    for i,(cizge,baslangic) in enumerate(negatif_cevrim_testleri,1):
        for ad,algoritma in algoritmalar:
            aciklama=""
            if algoritma is not Bellman_Ford:
                durum,bulunan="Atlandı","Atlandı"
                aciklama=dijkstra_uyarisi
            else:
                durum,bulunan=sonucu_kontrol_et(algoritma,cizge,baslangic,None,cevrim_bekleniyor=True)
                if durum=="PASSED":
                    cevrim_basarili+=1
                else:
                    beklenmeyen+=1
                    cikis_kodu=max(cikis_kodu,2 if durum=="ERROR" else 1)
            satir={"tur":"Negatif çevrim","no":i,"ad":ad,"baslangic":baslangic,
                   "beklenen":"Negatif çevrim","bulunan":bulunan,"durum":durum,"aciklama":aciklama}
            if bildir is None:
                negatif_satiri_yaz(satir)
            else:
                bildir("negatif",satir)

    sonuc={"dizi":basarilar[0],"yigin":basarilar[1],"bellman":basarilar[2],
           "cevrim":cevrim_basarili,"kenar_toplam":len(negatif_kenar_testleri),
           "cevrim_toplam":len(negatif_cevrim_testleri),"sinirlamalar":sinirlamalar,
           "beklenmeyen":beklenmeyen,"cikis_kodu":cikis_kodu}
    if bildir is None:
        print(f"\n{negatif_ozeti(sonuc)}")
    else:
        bildir("ozet",sonuc)
    return sonuc
if __name__=="__main__":
    try:
        sonuc=negatif_testleri_calistir()
    except Exception as hata:
        print(f"Çalışma hatası. {hata}")
        raise SystemExit(2)
    raise SystemExit(sonuc["cikis_kodu"])
