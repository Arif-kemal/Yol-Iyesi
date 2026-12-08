import random
from cizge_uretimi import cizge_uret
from Liste_Dijkstra import Dizi_Dijkstra
from yigin_dijkstra import Dijkstra_yigin
from bellman_ford import Bellman_Ford
from kontrol_algoritmasi import Kontrol_Dijkstra

dizi_basarili=0#bunları yapmak nasıl aklıam gelmez ilk başta
yigin_basarili=0
bellman_basarili=0
cizge_boyutlari=[(100,"seyrek"),(500,"seyrek"),(1000,"seyrek"),(2000,"seyrek"),(5000,"seyrek"),
                 (100,"yogun"),(500,"yogun"),(1000,"yogun")]
for i in range(50):
    #rastgele düğüm ve kenar sayısı belirle
    dugum_sayisi,cizge_turu=cizge_boyutlari[i%len(cizge_boyutlari)]
    if cizge_turu=="seyrek":
        kenar_sayisi=4*dugum_sayisi
    else:
        kenar_sayisi=(dugum_sayisi*dugum_sayisi)//4

    #graphı oluştur ve başlangıç düğümünü seç
    cizge=cizge_uret(dugum_sayisi,kenar_sayisi)
    baslangic=random.randrange(dugum_sayisi)

    sonuc1=Dizi_Dijkstra(cizge,baslangic)
    sonuc2=Dijkstra_yigin(cizge,baslangic)
    sonuc3=Bellman_Ford(cizge,baslangic)

    beklenen=Kontrol_Dijkstra(cizge,baslangic)
    #sonuçları karşılaştır
    print(f"\nTest {i+1}:")

    if sonuc1==beklenen:
        dizi_basarili+=1
        print("Dizi Dijkstra: PASSED")
    else:
        print("Dizi Dijkstra: FAILED")

    if sonuc2==beklenen:
        yigin_basarili+=1
        print("Yigin Dijkstra: PASSED")
    else:
        print("Yigin Dijkstra: FAILED")

    if sonuc3==beklenen:
        bellman_basarili+=1
        print("Bellman Ford: PASSED")
    else:
        print("Bellman Ford: FAILED")

    if sonuc1!=beklenen or sonuc2!=beklenen or sonuc3!=beklenen:
        print("Cizge:",cizge)
        print("Baslangic:",baslangic)
        print("Beklenen:",beklenen)
        print("Dizi Dijkstra:",sonuc1)
        print("Yigin Dijkstra:",sonuc2)
        print("Bellman Ford:",sonuc3)
print()
print()
print()#yok ben eşşşeğim 3 tane boşluk için 3 tane print açarım
print(f"Dizi Dijkstra: {dizi_basarili}/50")
print(f"Yigin Dijkstra: {yigin_basarili}/50")
print(f"Bellman Ford: {bellman_basarili}/50")    
