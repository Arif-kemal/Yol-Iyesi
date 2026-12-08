def yukari_tasi(yigin,indeks):
    while indeks>0:
        parent=(indeks-1)//2
        if yigin[indeks]<yigin[parent]:
            yigin[indeks],yigin[parent]=yigin[parent],yigin[indeks]
            yukari_tasi(yigin,parent)#aı'a kontrol ettirirken burda indeks=parent dememi söylüyor ama bu kod %100 el yapımı olacak ülen
        else:
            break    

def asagi_tasi(yigin,indeks):
    n=len(yigin)
    while True:
        kucuk=indeks
        sag=2*indeks+2
        sol=2*indeks+1
        if sol<n and yigin[sol]<yigin[kucuk]:
            kucuk=sol
        if sag<n and yigin[sag]<yigin[kucuk]:
            kucuk=sag

        if kucuk!=indeks:
            yigin[indeks],yigin[kucuk]=yigin[kucuk],yigin[indeks]
            indeks=kucuk
        else:
            break

def yigina_ekle(yigin,uzaklik,dugum):
    yigin.append((uzaklik,dugum))
    yukari_tasi(yigin,len(yigin)-1)


def yigindan_cikar(yigin):
    if len(yigin)==0:
        return None
    en_kucuk=yigin[0]
    yigin[0]=yigin[-1]
    yigin.pop()
    asagi_tasi(yigin,0)
    return en_kucuk

def Dijkstra_yigin(cizge,baslangic):
    n=len(cizge)
    mesafe=[float("inf")]*n
    mesafe[baslangic]=0
    yigin=[]

    yigina_ekle(yigin,0,baslangic)

    while len(yigin)>0:#varya burda n2=len(yigin) demiştim süreklihata veriyordu
        uzaklik,secilen=yigindan_cikar(yigin)

        if uzaklik>mesafe[secilen]:
            continue

        for komsu,agirlik in cizge[secilen]:
            yeni_uzaklik=uzaklik+agirlik
            if yeni_uzaklik<mesafe[komsu]:
                mesafe[komsu]=yeni_uzaklik
                yigina_ekle(yigin,yeni_uzaklik,komsu)
    return mesafe                

