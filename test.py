import random
from cizge_uretimi import cizge_uret
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford

basarili=0
basarisiz=0

for i in range(50):

    # Rastgele düğüm ve kenar sayısı belirle
    dugum_sayisi=random.randint(2,30)
    kenar_sayisi=random.randint(0,dugum_sayisi*(dugum_sayisi-1))

    # Çizgeyi oluştur ve başlangıç düğümünü seç
    cizge=cizge_uret(dugum_sayisi,kenar_sayisi)
    baslangic=random.randrange(dugum_sayisi)

    # Üç algoritmayı aynı çizgede çalıştır
    sonuc1=Dizi_Dijkstra(cizge,baslangic)
    sonuc2=Dijkstra_yigin(cizge,baslangic)
    sonuc3=Bellman_Ford(cizge,baslangic)

    # Sonuçları karşılaştır
    if sonuc1==sonuc2==sonuc3:
        basarili+=1
        print(f"Test {i+1}: PASSED")
    else:
        basarisiz+=1
        print(f"Test {i+1}: FAILED")
        print("Cizge:",cizge)
        print("Baslangic:",baslangic)
        print("Dizi Dijkstra:",sonuc1)
        print("Yigin Dijkstra:",sonuc2)
        print("Bellman Ford:",sonuc3)

print("------------------------------")
print(f"Basarili test: {basarili}/50")
print(f"Basarisiz test: {basarisiz}/50")
