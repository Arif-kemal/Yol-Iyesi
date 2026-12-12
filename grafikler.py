import csv
import math
from matplotlib.figure import Figure

algoritmalar={
    "Dizi Dijkstra":("Dizi Dijkstra","O(V²)","#0072B2","o"),
    "Yigin Dijkstra":("Yığın Dijkstra","O((V+E) log V)","#B14C07","s"),
    "Bellman-Ford":("Bellman-Ford","O(VE)","#007E5F","^")
}
cizge_turleri={
    "seyrek":("Seyrek","E ≈ 4V",[100,500,1000,2000,5000,10000],5000),
    "yogun":("Yoğun","E ≈ V²/4",[100,500,1000,2000],1000)
}
def sonuclari_oku(dosya_adi="sonuclar.csv"):
    tekrar_sayisi=7
    sonuclar={}
    gerekli_alanlar=["algoritma","cizge_turu","dugum_sayisi","kenar_sayisi","ortalama_sure_sn",
                     "teorik_karmasiklik","sure_karmasiklik_orani","basarili_kontrol"]
    durum_alanlari=[f"durum_{tekrar}" for tekrar in range(1,tekrar_sayisi+1)]
    with open(dosya_adi,newline="",encoding="utf-8") as dosya:
        okuyucu=csv.DictReader(dosya)
        alanlar=okuyucu.fieldnames or []
        eksik_alanlar=[alan for alan in gerekli_alanlar if alan not in alanlar]
        if eksik_alanlar:
            raise ValueError(f"Eksik sütunlar: {', '.join(eksik_alanlar)}")
        durum_var=any(alan in alanlar for alan in durum_alanlari)
        #yedi tekrarı da geçen ölçümleri al
        for satir_no,satir in enumerate(okuyucu,2):
            ad=satir["algoritma"]
            cizge_turu=satir["cizge_turu"]
            try:
                dugum_sayisi=int(satir["dugum_sayisi"])
                if ad not in algoritmalar or cizge_turu not in cizge_turleri:
                    raise ValueError("bilinmeyen algoritma veya çizge türü.")
                _,_,dugum_sayilari,bellman_siniri=cizge_turleri[cizge_turu]
                if dugum_sayisi not in dugum_sayilari:
                    raise ValueError("Bu düğüm sayısı ölçüm planında yok")
                if ad=="Bellman-Ford" and dugum_sayisi>bellman_siniri:
                    raise ValueError("Bellman-Ford düğüm sınırını geçtik kaptan")
                basarili=int(satir["basarili_kontrol"])
                if basarili!=tekrar_sayisi:
                    raise ValueError(f"{basarili}/{tekrar_sayisi} kontrol geçti.")
                if durum_var and any(satir.get(alan)!="PASSED" for alan in durum_alanlari):
                    raise ValueError("tekrar ederken hata oluştu")
                kenar_sayisi=int(satir["kenar_sayisi"])
                ortalama=float(satir["ortalama_sure_sn"])
                karmasiklik=float(satir["teorik_karmasiklik"])
                oran=float(satir["sure_karmasiklik_orani"])
                if kenar_sayisi<0 or karmasiklik<=0 or not all(
                    math.isfinite(deger) and deger>=0 for deger in (ortalama,karmasiklik,oran)
                ):
                    raise ValueError("bir hata var kenar,süre veya karmaşıklık olabilir")

                anahtar=(cizge_turu,ad,dugum_sayisi)
                if anahtar in sonuclar:
                    raise ValueError("yinelenen ölçüm")
                sonuclar[anahtar]=(kenar_sayisi,ortalama,karmasiklik,oran)
            except (TypeError,ValueError) as hata:
                print(f"Geçersiz sonuç satır {satir_no}: {ad} {cizge_turu} V={satir['dugum_sayisi']}  {hata}")
    return sonuclar

def grafik_ciz(sonuclar,cizge_turu,dosya_adi=None,pencere=True):
    tur_adi,yogunluk,dugum_sayilari,bellman_siniri=cizge_turleri[cizge_turu]
    if pencere:
        import matplotlib.pyplot as plt
        figur,eksen=plt.subplots(figsize=(10.5,5.6),facecolor="white")
    else:
        #terminalden png kaydederken pencere oluşturma
        figur=Figure(figsize=(10.5,5.6),facecolor="white")
        eksen=figur.subplots()
    tum_sureler=[]
    for ad,(etiket,karmasiklik,renk,isaret) in algoritmalar.items():
        dugumler=[]
        sureler=[]
        for dugum_sayisi in dugum_sayilari:
            if ad=="Bellman-Ford" and dugum_sayisi>bellman_siniri:
                continue
            anahtar=(cizge_turu,ad,dugum_sayisi)
            if anahtar not in sonuclar:
                print(f"eksik bir ölçme oldu: {etiket} {tur_adi} V={dugum_sayisi}")
                continue
            dugumler.append(dugum_sayisi)
            _,ortalama,_,_=sonuclar[anahtar]
            sureler.append(ortalama*1000)
        if sureler:
            eksen.plot(dugumler,sureler,color=renk,marker=isaret,linewidth=1.8,label=f"{etiket} {karmasiklik}")
            tum_sureler.extend(sureler)
    figur.suptitle(f"{tur_adi} çizgelerde algoritma performansı",y=0.95,fontsize=15,fontweight="bold")
    figur.text(0.5,0.89,yogunluk,ha="center",fontsize=11)
    eksen.set_xlabel("düğüm sayısı(V)")
    eksen.set_facecolor("white")
    eksen.set_xticks(dugum_sayilari)
    eksen.set_xlim(0,dugum_sayilari[-1]*1.05)
    eksen.tick_params(axis="x",labelsize=9)
    eksen.margins(y=0.12)
    logaritmik=len(tum_sureler)>0 and min(tum_sureler)>0
    if logaritmik:
        eksen.set_yscale("log")
        eksen.set_ylabel("ortalama çalışma süresi")
    else:
        eksen.set_ylabel("ortalama çalışma süresi ms")
    eksen.set_axisbelow(True)
    eksen.grid(color="#dce2e7",linewidth=0.7)
    if tum_sureler:
        eksen.legend()
    else:
        eksen.text(0.5,0.5,"geçerli ölçüm bulamadım",ha="center",va="center",transform=eksen.transAxes)

    figur.text(0.5,0.028,"V:düğüm sayısı    E:kenar sayısı    ölçümler 7 denemenin ortudur\n"
               "zaman düz bir çemberdir",ha="center",fontsize=9)
    figur.subplots_adjust(left=0.10,right=0.965,bottom=0.19,top=0.84)
    if dosya_adi is None:
        dosya_adi=f"{cizge_turu}.png"
    figur.savefig(dosya_adi,dpi=300)
    return figur

def tabloyu_yaz(sonuclar):
    for cizge_turu,ad,dugum_sayisi in sorted(sonuclar,key=lambda anahtar:(anahtar[0],anahtar[2],anahtar[1])):
        kenar_sayisi,ortalama,karmasiklik,_=sonuclar[cizge_turu,ad,dugum_sayisi]
        etiket=algoritmalar[ad][0].lower()
        ortalama_ms=ortalama*1000
        sure=f"{ortalama_ms:.3f}".replace(".",",")
        teorik=f"{karmasiklik:.2f}".rstrip("0").rstrip(".").replace(".",",")
        katsayi,us=f"{ortalama_ms/karmasiklik:.5e}".split("e")
        katsayi=katsayi.rstrip("0").rstrip(".").replace(".",",")
        oran=f"{katsayi}*10^{int(us)}" if ortalama_ms else "0"
        print(f"{etiket} {cizge_turu} d.{dugum_sayisi} k.{kenar_sayisi} ort. {sure} ms  teorik: {teorik}  oran: {oran}")
if __name__=="__main__":
    import matplotlib.pyplot as plt
    try:
        sonuclar=sonuclari_oku()
    except (OSError,ValueError,csv.Error) as hata:
        raise SystemExit(f"sonuclar.csv okuyamadım: {hata}")
    for cizge_turu in cizge_turleri:
        grafik_ciz(sonuclar,cizge_turu)
    tabloyu_yaz(sonuclar)
    plt.show()
