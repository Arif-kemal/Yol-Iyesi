def Bellman_Ford(cizge,baslangic):
    n=len(cizge)
    mesafe=[float("inf")]*n
    mesafe[baslangic]=0

    for i in range(n-1):
        degisim=False
        for dugum in range(n):
            if mesafe[dugum]==float("inf"):#daha ualşamdığımız sonsuz olsun
                continue
            for komsu,agirlik in cizge[dugum]:
                yeni_uzaklik=mesafe[dugum]+agirlik

                if yeni_uzaklik<mesafe[komsu]:
                    mesafe[komsu]=yeni_uzaklik
                    degisim=True
        if degisim==False:
            break

    #negatif loop kontrolü
    for dugum in range(n):
        for komsu,agirlik in cizge[dugum]:
            if mesafe[dugum]+agirlik<mesafe[komsu]:
                print("Negatif çevrim bulundu.")
                return None
    return mesafe
