import random

def cizge_uret(dugum_sayisi,kenar_sayisi):
    if dugum_sayisi<0 or kenar_sayisi<0:
        raise ValueError("düğüm ve kenar sayıları negatif olamaz")
    if kenar_sayisi>dugum_sayisi*(dugum_sayisi-1):
        raise ValueError("Bu düğüm sayısı için istenen kenar sayısı mümkün değil")#acep kurallarıda mı belirtsem graph teorisi için 

    cizge=[[] for _ in range(dugum_sayisi)]
    kullanilan_kenarlar=set()
    while len(kullanilan_kenarlar)<kenar_sayisi:
        baslangic=random.randrange(dugum_sayisi)
        hedef=random.randrange(dugum_sayisi)
        if baslangic==hedef:
            continue
        kenar=(baslangic,hedef)
        if kenar in kullanilan_kenarlar:
            continue
        agirlik=random.randint(1,10)
        cizge[baslangic].append((hedef,agirlik))
        kullanilan_kenarlar.add(kenar)
    return cizge
