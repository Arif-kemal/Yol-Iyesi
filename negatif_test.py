from contextlib import redirect_stdout
from io import StringIO
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford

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

def mesafeleri_yaz(mesafeler):
    if not isinstance(mesafeler,list):
        return "geçersiz mesafe listesi"
    return "["+",".join("∞" if mesafe==sonsuz else str(mesafe) for mesafe in mesafeler)+"]"

def cevrimi_kontrol_et(cizge,baslangic):
    #bellman-ford'un kendi çevrim mesajını bir kez daha yazma
    cikti=StringIO()
    try:
        with redirect_stdout(cikti):
            return Bellman_Ford(cizge,baslangic) is None
    finally:
        for satir in cikti.getvalue().splitlines():
            if satir!="Negatif çevrim bulundu.":
                print(satir)

def negatif_testleri_calistir():
    algoritmalar=(("dizi dijkstra",Dizi_Dijkstra),("yığın dijkstra",Dijkstra_yigin),
                  ("bellman-ford",Bellman_Ford))
    basarilar=[0,0,0]
    cevrim_basarili=0
    cikis_kodu=0

    for i,(cizge,baslangic,beklenen) in enumerate(negatif_kenar_testleri,1):
        if i>1:
            print()
        print(f"{i}. soru\nbeklenen: {mesafeleri_yaz(beklenen)}\n")
        for sira,(ad,algoritma) in enumerate(algoritmalar):
            try:
                bulunan=algoritma(cizge,baslangic)
            except Exception as hata:
                print(f"{ad}: ERROR\n{hata}")
                cikis_kodu=2
                continue
            if bulunan==beklenen:
                basarilar[sira]+=1
                print(f"{ad}: PASSED")
            else:
                print(f"{ad}: FAILED\nbulunan: {mesafeleri_yaz(bulunan)}")
                #ikinci sorudaki bilinen dizi dijkstra karşı örneği
                if not (i==2 and sira==0 and bulunan==[0,-1,4,3]):
                    cikis_kodu=max(cikis_kodu,1)

    for i,(cizge,baslangic) in enumerate(negatif_cevrim_testleri,len(negatif_kenar_testleri)+1):
        print(f"\n{i}. soru - negatif loop\nbeklenen: negatif loop\n")
        print("dizi dijkstra: atlandı\nyığın dijkstra: atlandı")
        try:
            tespit_edildi=cevrimi_kontrol_et(cizge,baslangic)
        except Exception as hata:
            print(f"bellman-ford: ERROR\n{hata}")
            cikis_kodu=2
            continue
        if tespit_edildi:
            cevrim_basarili+=1
            print("bellman-ford: PASSED")
        else:
            print("bellman-ford: FAILED\nbulunan: negatif loop tespit edilemedi")
            cikis_kodu=max(cikis_kodu,1)

    print("\nnegatif kenar testleri\n")
    for (ad,_),sayi in zip(algoritmalar,basarilar):
        print(f"{ad}: {sayi}/{len(negatif_kenar_testleri)}")
    print(f"\nnegatif loop testleri\n\nbellman-ford: {cevrim_basarili}/{len(negatif_cevrim_testleri)}")
    return cikis_kodu

if __name__=="__main__":
    raise SystemExit(negatif_testleri_calistir())
