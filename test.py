import random
from cizge_uretimi import cizge_uret
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from kontrol_algoritmasi import Kontrol_Dijkstra

basarili=0
basarisiz=0

for i in range(50):

    #rastgele düğüm ve kenar sayısı belirle
    dugum_sayisi=random.randint(2,30)
    kenar_sayisi=random.randint(0,dugum_sayisi*(dugum_sayisi-1))

    #graphı oluştur ve başlangıç düğümünü seç
    cizge=cizge_uret(dugum_sayisi,kenar_sayisi)
    baslangic=random.randrange(dugum_sayisi)

    sonuc1=Dizi_Dijkstra(cizge,baslangic)
    sonuc2=Dijkstra_yigin(cizge,baslangic)
    sonuc3=Bellman_Ford(cizge,baslangic)

    beklenen=Kontrol_Dijkstra(cizge,baslangic)

    #sonuçları karşılaştır
    if sonuc1==beklenen and sonuc2==beklenen and sonuc3==beklenen:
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
