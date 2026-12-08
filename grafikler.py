import csv
import math
import matplotlib.pyplot as plt

algoritmalar={
    "Dizi Dijkstra":("Dizi Tabanlı Dijkstra","#0072B2","o"),
    "Yigin Dijkstra":("Yığın Tabanlı Dijkstra","#D55E00","s"),
    "Bellman-Ford":("Bellman-Ford","#009E73","^")
}

# Düğüm sayıları ve Bellman-Ford sınırları benchmark ile aynı.
cizge_turleri={
    "seyrek":("Seyrek",[100,500,1000,2000,5000,10000],5000),
    "yogun":("Yoğun",[100,500,1000,2000],1000)
}

def sonuclari_oku():
    sonuclar={}
    gerekli_alanlar=["algoritma","cizge_turu","dugum_sayisi","kenar_sayisi","ortalama_sure_sn",
                     "teorik_karmasiklik","sure_karmasiklik_orani","basarili_kontrol"]
    durum_alanlari=[f"durum_{tekrar}" for tekrar in range(1,8)]
    with open("sonuclar.csv",newline="",encoding="utf-8") as dosya:
        okuyucu=csv.DictReader(dosya)
        alanlar=okuyucu.fieldnames or []
        eksik_alanlar=[alan for alan in gerekli_alanlar if alan not in alanlar]
        if eksik_alanlar:
            raise ValueError(f"Eksik sütunlar | {', '.join(eksik_alanlar)}")
        durum_var=any(alan in alanlar for alan in durum_alanlari)

        # Yalnızca yedi kontrolü geçen ölçümleri al.
        for satir_no,satir in enumerate(okuyucu,2):
            ad=satir["algoritma"]
            cizge_turu=satir["cizge_turu"]
            try:
                dugum_sayisi=int(satir["dugum_sayisi"])
                if ad not in algoritmalar or cizge_turu not in cizge_turleri:
                    raise ValueError("Bilinmeyen algoritma veya çizge türü.")
                _,dugum_sayilari,bellman_siniri=cizge_turleri[cizge_turu]
                if dugum_sayisi not in dugum_sayilari or (ad=="Bellman-Ford" and dugum_sayisi>bellman_siniri):
                    raise ValueError("Bu düğüm sayısı ölçüm planında yok.")
                basarili=int(satir["basarili_kontrol"])
                if basarili!=7:
                    raise ValueError(f"{basarili}/7 kontrol geçti.")
                if durum_var and any(satir.get(alan)!="PASSED" for alan in durum_alanlari):
                    raise ValueError("Tekrar durumları eksik veya başarısız.")

                kenar_sayisi=int(satir["kenar_sayisi"])
                ortalama=float(satir["ortalama_sure_sn"])
                karmasiklik=float(satir["teorik_karmasiklik"])
                oran=float(satir["sure_karmasiklik_orani"])
                if kenar_sayisi<0 or karmasiklik<=0 or not all(
                    math.isfinite(deger) and deger>=0 for deger in (ortalama,karmasiklik,oran)
                ):
                    raise ValueError("Kenar sayısı, süre, karmaşıklık veya oran geçersiz.")

                anahtar=(cizge_turu,ad,dugum_sayisi)
                if anahtar in sonuclar:
                    raise ValueError("Yinelenen ölçüm.")
                sonuclar[anahtar]=(kenar_sayisi,ortalama,karmasiklik,oran)
            except (TypeError,ValueError) as hata:
                print(f"Geçersiz sonuç | Satır {satir_no} | {ad} | {cizge_turu} | V={satir['dugum_sayisi']} | {hata}")
    return sonuclar

def grafik_ciz(sonuclar,cizge_turu):
    tur_adi,dugum_sayilari,bellman_siniri=cizge_turleri[cizge_turu]
    figur,eksen=plt.subplots(figsize=(9,5.2))
    tum_sureler=[]
    for ad,(etiket,renk,isaret) in algoritmalar.items():
        dugumler=[]
        sureler=[]
        for dugum_sayisi in sorted(dugum_sayilari):
            if ad=="Bellman-Ford" and dugum_sayisi>bellman_siniri:
                continue
            anahtar=(cizge_turu,ad,dugum_sayisi)
            if anahtar not in sonuclar:
                print(f"Eksik geçerli ölçüm | {etiket} | {tur_adi} | V={dugum_sayisi}")
                continue
            dugumler.append(dugum_sayisi)
            sureler.append(sonuclar[anahtar][1])
        if sureler:
            eksen.plot(dugumler,sureler,color=renk,marker=isaret,linewidth=2,label=etiket)
            tum_sureler.extend(sureler)

    eksen.set_title(f"{tur_adi} Çizgelerde Algoritma Performansı",pad=12)
    eksen.set_xlabel("Düğüm sayısı")
    eksen.set_xticks(dugum_sayilari)
    eksen.set_ylabel("Ortalama çalışma süresi (s)")
    # Küçük süreler de okunabilsin.
    if tum_sureler and min(tum_sureler)>0:
        eksen.set_yscale("log")
        eksen.set_ylabel("Ortalama çalışma süresi (s, log ölçek)")
    eksen.set_axisbelow(True)
    eksen.grid(alpha=0.25)
    if tum_sureler:
        eksen.legend(loc="upper left")
    else:
        eksen.text(0.5,0.5,"Geçerli ölçüm yok",ha="center",va="center",transform=eksen.transAxes)
    figur.tight_layout()
    figur.savefig(f"{cizge_turu}.png",dpi=300)

def tabloyu_yaz(sonuclar):
    baslik=f"{'Algoritma':<22} {'Çizge':<6} {'Düğüm':>5} {'Kenar':>7} {'Ort. (s)':>11} {'Teorik T':>11} {'Süre / T':>11}"
    print(f"\n{baslik}")
    print("-"*len(baslik))
    for cizge_turu,ad,dugum_sayisi in sorted(sonuclar):
        kenar_sayisi,ortalama,karmasiklik,oran=sonuclar[cizge_turu,ad,dugum_sayisi]
        etiket=algoritmalar[ad][0]
        tur_adi=cizge_turleri[cizge_turu][0]
        print(f"{etiket:<22} {tur_adi:<6} {dugum_sayisi:>5} {kenar_sayisi:>7} {ortalama:>11.6g} {karmasiklik:>11.6g} {oran:>11.6g}")

if __name__=="__main__":
    try:
        sonuclar=sonuclari_oku()
    except (OSError,ValueError,csv.Error) as hata:
        raise SystemExit(f"sonuclar.csv okunamadı | {hata}")
    for cizge_turu in cizge_turleri:
        grafik_ciz(sonuclar,cizge_turu)
    tabloyu_yaz(sonuclar)
    plt.show()
