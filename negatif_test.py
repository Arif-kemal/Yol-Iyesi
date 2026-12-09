from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford

def sonucu_kontrol_et(ad,algoritma,cizge,baslangic,beklenen):
    try:
        sonuc=algoritma(cizge,baslangic)
    except Exception as hata:
        print(f"{ad}: ERROR | {type(hata).__name__} {hata}")
        return False

    if sonuc==beklenen:
        print(f"{ad}: PASSED | Bulunan {sonuc}")
        return True
    print(f"{ad}: FAILED | Bulunan {sonuc}")
    return False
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
def negatif_testleri_calistir():
    print("negatif kenar testleri")
    dizi_basarili=0
    yigin_basarili=0
    bellman_basarili=0
    for i,(cizge,baslangic,beklenen) in enumerate(negatif_kenar_testleri,1):
        print(f"\nTest {i} | Başlangıç {baslangic} | Beklenen {beklenen}")
        print("Graph",cizge)
        if i==2:
            print("beklediğimiz dizi dijkstra hatası. 2->1 işlenmiş 1'in mesafesini düşürdüğü için1->3 tekrar denenmez.")
        if sonucu_kontrol_et("dizi dijkstra",Dizi_Dijkstra,cizge,baslangic,beklenen):
            dizi_basarili+=1
        if sonucu_kontrol_et("yığın dijkstra",Dijkstra_yigin,cizge,baslangic,beklenen):
            yigin_basarili+=1
        if sonucu_kontrol_et("bellman-ford",Bellman_Ford,cizge,baslangic,beklenen):
            bellman_basarili+=1

    kenar_testi_sayisi=len(negatif_kenar_testleri)
    print("\nnegatif kenar açıklaması")
    print(f"dizi dijkstra: {dizi_basarili}/{kenar_testi_sayisi}")
    print(f"Yığın dijkstra: {yigin_basarili}/{kenar_testi_sayisi}")
    print(f"bellman-ford: {bellman_basarili}/{kenar_testi_sayisi}")

    print("\nnegatif çevrim testleri")
    print("Yığın Dijkstra mesafesi azalan düğümü tekrar işler ve negatif çevrimde durmayabilir.")
    cevrim_basarili=0
    for i,(cizge,baslangic) in enumerate(negatif_cevrim_testleri,1):
        print(f"\ntest {i} | başlangıç {baslangic} | beklenen None")
        print("graph",cizge)
        #negatfi looplar için bellamn ford çalıştırılıyor
        if sonucu_kontrol_et("bellman-ford",Bellman_Ford,cizge,baslangic,None):
            cevrim_basarili+=1

    cevrim_testi_sayisi=len(negatif_cevrim_testleri)
    print("\nnegatif çevrim özeti")
    print(f"bellman-Ford: {cevrim_basarili}/{cevrim_testi_sayisi}")
    print(f"dizi dijkstra: SKIPPED ({cevrim_testi_sayisi})")
    print(f"yığın dijkstra: SKIPPED ({cevrim_testi_sayisi})")
    return {"dizi":dizi_basarili,"yigin":yigin_basarili,"bellman":bellman_basarili,
            "cevrim":cevrim_basarili,"kenar_toplam":kenar_testi_sayisi,"cevrim_toplam":cevrim_testi_sayisi}
if __name__=="__main__":
    negatif_testleri_calistir()
