import csv
import math
from matplotlib.figure import Figure
from benchmark import bilimsel_oran,tekrar_sayisi,teorik_deger,turkce_sayi

algoritmalar={
    "Dizi Dijkstra":("Dizi Dijkstra","O(V²)","#0072B2","o"),
    "Yigin Dijkstra":("Yığın Dijkstra","O((V+E) log V)","#B14C07","s"),
    "Bellman-Ford":("Bellman-Ford","O(VE)","#007E5F","^")
}
cizge_turleri={
    "seyrek":("Seyrek","E ≈ 4V",[100,500,1000,2000,5000,10000],5000),
    "yogun":("Yoğun","E ≈ V²/4",[100,500,1000,2000],1000)
}
def sonuclari_oku(dosya_adi="sonuclar.csv",ayrintili=False):
    sonuclar={}
    ayrintilar=[]
    sure_alanlari=[f"sure_{tekrar}_sn" for tekrar in range(1,tekrar_sayisi+1)]
    gerekli_alanlar=["algoritma","cizge_turu","dugum_sayisi","kenar_sayisi","ortalama_sure_sn",
                     "teorik_karmasiklik","sure_karmasiklik_orani","basarili_kontrol"]
    durum_alanlari=[f"durum_{tekrar}" for tekrar in range(1,tekrar_sayisi+1)]
    with open(dosya_adi,newline="",encoding="utf-8") as dosya:
        okuyucu=csv.DictReader(dosya)
        alanlar=okuyucu.fieldnames or []
        if ayrintili:
            gerekli_alanlar+=["baslangic"]+sure_alanlari
        eksik_alanlar=[alan for alan in gerekli_alanlar if alan not in alanlar]
        if eksik_alanlar:
            raise ValueError(f"Eksik sütunlar | {', '.join(eksik_alanlar)}")
        durum_var=any(alan in alanlar for alan in durum_alanlari)
        #yalnızca yedi ölçümdede doğru olnalrı alıyoruz zaten diğer türlü hatalı sonuç çıkarttığı için belirtmeye bile gerek yok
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
                if ayrintili:
                    baslangic=int(satir["baslangic"])
                    sureler=[float(satir[alan]) for alan in sure_alanlari]
                    beklenen_kenar=4*dugum_sayisi if cizge_turu=="seyrek" else dugum_sayisi**2//4
                    if kenar_sayisi!=beklenen_kenar or not 0<=baslangic<dugum_sayisi:
                        raise ValueError("Kenar sayısı veya başlangıç düğümü geçersiz.")
                    if not all(math.isfinite(sure) and sure>=0 for sure in sureler):
                        raise ValueError("Tekrar süreleri geçersiz.")
                    if None in satir or not math.isclose(ortalama,sum(sureler)/tekrar_sayisi):
                        raise ValueError("CSV alanları veya ortalama süre geçersiz.")
                    if (not math.isclose(karmasiklik,teorik_deger(ad,dugum_sayisi,kenar_sayisi))
                            or not math.isclose(oran,ortalama/karmasiklik)):
                        raise ValueError("Teorik değer veya süre oranı geçersiz.")
                    satir_verisi=[ad,cizge_turu,dugum_sayisi,kenar_sayisi,baslangic]+sureler
                    satir_verisi+=[ortalama,karmasiklik,oran,basarili]+["PASSED"]*tekrar_sayisi
                    ayrintilar.append(satir_verisi)
                sonuclar[anahtar]=(kenar_sayisi,ortalama,karmasiklik,oran)
            except (TypeError,ValueError) as hata:
                if ayrintili:
                    raise ValueError(f"CSV satırı {satir_no} geçersiz. {hata}") from hata
                print(f"Geçersiz sonuç | Satır {satir_no} | {ad} | {cizge_turu} | V={satir['dugum_sayisi']} | {hata}")
    if ayrintili:
        beklenen=set()
        for tur,(_,_,boyutlar,sinir) in cizge_turleri.items():
            for v in boyutlar:
                for ad in algoritmalar:
                    if ad!="Bellman-Ford" or v<=sinir:
                        beklenen.add((tur,ad,v))
        if sonuclar.keys()!=beklenen:
            raise ValueError("CSV, deney planındaki tüm ölçümleri içermiyor.")
        return sonuclar,ayrintilar
    return sonuclar

def grafik_ciz(sonuclar,cizge_turu,dosya_adi=None,gomulu=False):
    tur_adi,yogunluk,dugum_sayilari,bellman_siniri=cizge_turleri[cizge_turu]
    #tk içine yerleşecek şekil için ayrı pyplot penceresi açma
    if gomulu:
        figur=Figure(figsize=(10.5,4.5),facecolor="white")
        eksen=figur.subplots()
    else:
        import matplotlib.pyplot as plt
        figur,eksen=plt.subplots(figsize=(10.5,5.6),facecolor="white")
    tum_sureler=[]
    etiketler=[]
    for ad,(etiket,karmasiklik,renk,isaret) in algoritmalar.items():
        dugumler=[]
        sureler=[]
        for dugum_sayisi in dugum_sayilari:
            if ad=="Bellman-Ford" and dugum_sayisi>bellman_siniri:
                continue
            anahtar=(cizge_turu,ad,dugum_sayisi)
            if anahtar not in sonuclar:
                print(f"eksik bir ölçme oldu| {etiket} | {tur_adi} | V={dugum_sayisi}")
                continue
            dugumler.append(dugum_sayisi)
            _,ortalama,_,_=sonuclar[anahtar]
            sureler.append(ortalama*1000)
        if sureler:
            eksen.plot(dugumler,sureler,color=renk,marker=isaret,linewidth=1.8)
            tum_sureler.extend(sureler)
            etiketler.append((sureler[-1],dugumler[-1],etiket,karmasiklik,renk))
    figur.suptitle(f"{tur_adi} çizgelerde algoritma performansı",y=0.95,fontsize=15,fontweight="bold")#standartlar sanırım bu vdeioda öyleydi
    figur.text(0.5,0.89,yogunluk,ha="center",fontsize=11)
    eksen.set_xlabel("düğüm sayısı(V)")
    eksen.set_facecolor("white")
    eksen.set_xticks(dugum_sayilari)
    sag_sinir=dugum_sayilari[-1]*(1.45 if gomulu else 1.32)
    eksen.set_xlim(0,sag_sinir)
    eksen.tick_params(axis="x",labelsize=9)
    eksen.margins(y=0.12)
    logaritmik=len(tum_sureler)>0 and min(tum_sureler)>0
    if logaritmik:
        eksen.set_yscale("log")
        eksen.set_ylabel("ortalama çalışma süresi(ms,log ölçek)")
    else:
        eksen.set_ylabel("ortalama çalışma süresi (ms)")
    eksen.set_axisbelow(True)
    eksen.grid(color="#dce2e7",linewidth=0.7)
    alt,ust=eksen.get_ylim()
    if logaritmik:
        alt,ust=math.log10(alt),math.log10(ust)
    etiketler.sort()
    bosluk=0.12
    alt_sinir=0.08
    for i,(sure,dugum,etiket,karmasiklik,renk) in enumerate(etiketler):
        if logaritmik:
            yukseklik=math.log10(sure)
        else:
            yukseklik=sure
        konum=(yukseklik-alt)/(ust-alt)
        if dugum<dugum_sayilari[-1]:
            konum-=0.14
        ust_sinir=0.92-(len(etiketler)-i-1)*bosluk
        konum=max(alt_sinir,min(konum,ust_sinir))
        alt_sinir=konum+bosluk
        eksen.annotate(f"{etiket}\n{karmasiklik}",xy=(dugum,sure),
                       xytext=(dugum/sag_sinir+0.025,konum),textcoords="axes fraction",
                       color=renk,fontsize=9,va="center",
                       arrowprops={"arrowstyle":"-","color":renk,"linestyle":":","linewidth":0.8})
    if not etiketler:
        eksen.text(0.5,0.5,"geçerli ölçüm bulamadım",ha="center",va="center",transform=eksen.transAxes)

    figur.text(0.5,0.028,"V: Düğüm sayısı    E: Kenar sayısı    Her ölçüm 7 tekrarın ortalamasıdır.\n"
               "zaman düz bir çemberdir",ha="center",fontsize=9)
    figur.subplots_adjust(left=0.10,right=0.965,bottom=0.19,top=0.84)
    if not gomulu:
        if dosya_adi is None:
            dosya_adi=f"{cizge_turu}.png"
        figur.savefig(dosya_adi,dpi=300)
    return figur

def tabloyu_yaz(sonuclar):
    baslik=f"{'Algoritma':<15} {'Çizge':<6} {'Düğüm':>5} {'Kenar':>7} {'Ort. (s)':>11} {'Teorik T':>11} {'Süre / T (s)':>12}"
    print(f"\n{baslik}")
    print("-"*len(baslik))
    for cizge_turu,ad,dugum_sayisi in sorted(sonuclar):
        kenar_sayisi,ortalama,karmasiklik,oran=sonuclar[cizge_turu,ad,dugum_sayisi]
        etiket=algoritmalar[ad][0]
        tur_adi=cizge_turleri[cizge_turu][0]
        print(f"{etiket:<15} {tur_adi:<6} {dugum_sayisi:>5} {kenar_sayisi:>7} "
              f"{turkce_sayi(ortalama,8):>11} {turkce_sayi(karmasiklik):>11} {bilimsel_oran(oran):>12}")

if __name__=="__main__":
    import matplotlib.pyplot as plt#çağırmayı unutmuşum
    try:
        sonuclar=sonuclari_oku()
    except (OSError,ValueError,csv.Error) as hata:
        raise SystemExit(f"sonuclar.csv okuyamadım | {hata}")
    for cizge_turu in cizge_turleri:
        grafik_ciz(sonuclar,cizge_turu)
    tabloyu_yaz(sonuclar)
    plt.show()
