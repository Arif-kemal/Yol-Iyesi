def en_yakin_dugum(mesafe,ziyaret):
    kucuk=float("inf")
    secilen=-1
    n=len(mesafe)
    for i in range(n):
        if ziyaret[i]==False and mesafe[i]<kucuk:
            kucuk=mesafe[i]
            secilen=i
    return secilen 

def Dizi_Dijkstra(cizge,baslangic):
    n=len(cizge)
    mesafe=[float("inf")]*n
    ziyaret=[False]*n
    mesafe[baslangic]=0 

    for i in range(n):
        secilen=en_yakin_dugum(mesafe,ziyaret)

        if secilen==-1:
            break
        ziyaret[secilen]=True  

        for komsu,agirlik in cizge[secilen]:
            yeni=mesafe[secilen]+agirlik
            if yeni<mesafe[komsu]:
                mesafe[komsu]=yeni
    return mesafe        


cizge=[
    [(1,3),(2,10)],
    [(2,2)],
    []
]

print(Dizi_Dijkstra(cizge,0))