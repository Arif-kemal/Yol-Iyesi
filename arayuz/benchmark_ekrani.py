import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import tkinter as tk
from tkinter import filedialog,ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from benchmark import (benchmark_ozeti,bilimsel_oran,ozeti_hesapla,tekrar_sayisi,
                       toplam_olcum_sayisi,turkce_sayi)
from grafikler import algoritmalar,cizge_turleri,grafik_ciz,sonuclari_oku
from test_ekrani import tablo_olustur,tabloyu_temizle
#benchmark kodumdaki herşeyi arayuz için taşıdım ve grafik veyasyre çizdiriyorum
def kaydirilabilir_alan(sayfa):
    tuval=tk.Canvas(sayfa,background="white",highlightthickness=0)
    cubuk=ttk.Scrollbar(sayfa,orient="vertical",command=tuval.yview)
    tuval.configure(yscrollcommand=cubuk.set)
    cubuk.pack(side="right",fill="y")
    tuval.pack(side="left",fill="both",expand=True)
    icerik=ttk.Frame(tuval,style="Sayfa.TFrame",padding=(0,0,8,0))
    pencere=tuval.create_window(0,0,window=icerik,anchor="nw")
    def bolgeyi_ayarla(_olay):
        tuval.configure(scrollregion=tuval.bbox("all"))
    def genisligi_ayarla(olay):
        tuval.itemconfigure(pencere,width=olay.width)
    def tekerlekle_kaydir(olay):
        bilesen=olay.widget
        while bilesen is not None and bilesen!=tuval:
            bilesen=bilesen.master
        if bilesen is None:
            return
        yukari=olay.num==4 or (olay.num!=5 and olay.delta>0)
        tuval.yview_scroll(-3 if yukari else 3,"units")
        return "break"
    icerik.bind("<Configure>",bolgeyi_ayarla)
    tuval.bind("<Configure>",genisligi_ayarla)
    for olay in ("<Button-4>","<Button-5>","<MouseWheel>"):
        tuval.winfo_toplevel().bind(olay,tekerlekle_kaydir,add="+")
    return icerik

def benchmark_ekrani(sayfa,calistir,iptal_et,dugmeler,proje_klasoru):
    icerik=kaydirilabilir_alan(sayfa)
    durum=tk.StringVar(master=sayfa,value="Hazır")
    ilerleme_yazisi=tk.StringVar(master=sayfa)
    ozet_yazisi=tk.StringVar(master=sayfa)
    kaynak=tk.StringVar(master=sayfa)
    etkin_ozet=None
    gosterilen_csv=None
    gecici_klasor=None
    tamamlanan=0
    toplam=toplam_olcum_sayisi()
    csv_yolu=proje_klasoru/"sonuclar.csv"
    tuvaller=[]
    araclar=ttk.Frame(icerik,style="Sayfa.TFrame")
    araclar.pack(fill="x",pady=(0,8))
    ttk.Label(icerik,textvariable=durum,wraplength=750).pack(anchor="w")
    ilerleme=ttk.Progressbar(icerik,maximum=toplam,mode="determinate")
    ilerleme.pack(fill="x",pady=4)
    ttk.Label(icerik,textvariable=ilerleme_yazisi,wraplength=750).pack(anchor="w")
    ttk.Label(icerik,textvariable=ozet_yazisi,justify="left",wraplength=750).pack(anchor="w",pady=(8,4))
    ttk.Label(icerik,textvariable=kaynak,wraplength=750).pack(anchor="w",pady=(0,8))
    tablo=tablo_olustur(icerik,[("Çizge",72),("Algoritma",115),("V",55),("E",75),
                             ("Başlangıç",78),("Ort. süre (sn)",122),("Tekrar",75)],8)
    grafik_alani=ttk.Frame(icerik,style="Sayfa.TFrame")
    grafik_alani.pack(fill="x")
    ttk.Label(icerik,text="V = Düğüm sayısı    E = Kenar sayısı\n"
              "T = Teorik karmaşıklık fonksiyonunun değeri    Süre/T = Ölçülen sürenin teorik fonksiyona oranı\n"
              "Dizi Dijkstra: V²    Yığın Dijkstra: (V+E) log₂(V)    Bellman-Ford: V·E",
              justify="left",wraplength=750).pack(anchor="w",pady=(8,4))
    oran_tablosu=tablo_olustur(icerik,[("Çizge",80),("Algoritma",125),("V",72),
                                  ("T",150),("Süre/T (sn)",145)],8)
    def sonuclari_goster(sonuclar,ayrintilar,veri,etiket):
        nonlocal gosterilen_csv
        #önceki tuvalleri kaldır ki yeniden yükleme grafikleri çoğaltmasın
        for tuval in tuvaller:
            tuval.get_tk_widget().destroy()
            tuval.figure.clear()
        tuvaller.clear()
        tabloyu_temizle(tablo)
        tabloyu_temizle(oran_tablosu)
        for satir in ayrintilar:
            ad,tur,v,e,baslangic=satir[:5]
            ortalama,t,oran,basarili=satir[5+tekrar_sayisi:9+tekrar_sayisi]
            etiketler=(cizge_turleri[tur][0],algoritmalar[ad][0],turkce_sayi(v,0))
            tablo.insert("","end",values=etiketler+(turkce_sayi(e,0),baslangic,
                         turkce_sayi(ortalama,8),f"{basarili}/{tekrar_sayisi}"),tags=("PASSED",))
            oran_tablosu.insert("","end",values=etiketler+(turkce_sayi(t),bilimsel_oran(oran)))
        for tur in cizge_turleri:
            figur=grafik_ciz(sonuclar,tur,gomulu=True)
            tuval=FigureCanvasTkAgg(figur,master=grafik_alani)
            tuval.get_tk_widget().pack(fill="x",pady=4)
            tuval.draw_idle()
            tuvaller.append(tuval)
        gosterilen_csv=veri
        kaynak.set(etiket)

    def yukle():
        try:
            sonuclar,ayrintilar=sonuclari_oku(csv_yolu,ayrintili=True)
            veri=csv_yolu.read_bytes()
        except (OSError,ValueError,csv.Error) as hata:
            durum.set(f"Çalışma hatası. Mevcut CSV yüklenemedi. {hata}")
            return
        sonuclari_goster(sonuclar,ayrintilar,veri,"Tablo ve grafikler önceki başarılı deneye ait.")
        ozet=ozeti_hesapla(ayrintilar,csv_durumu="Mevcut sonuclar.csv dosyası yüklendi.")
        ozet_yazisi.set(benchmark_ozeti(ozet))
        ilerleme.configure(value=0)
        ilerleme_yazisi.set("")
        durum.set("Başarıyla tamamlandı")

    def csv_kaydet():
        if gosterilen_csv is None:
            durum.set("CSV kaydetmek için önce geçerli sonuçları yükle.")
            return
        secim=filedialog.asksaveasfilename(parent=sayfa,defaultextension=".csv",initialfile="sonuclar.csv",
                                          filetypes=[("CSV dosyaları","*.csv")])
        if not secim:
            return
        hedef=Path(secim)
        if hedef.resolve()==csv_yolu.resolve():
            durum.set("CSV kopyası için farklı bir dosya seç.")
            return
        try:
            with TemporaryDirectory(dir=hedef.parent) as klasor:
                kopya=Path(klasor)/hedef.name
                kopya.write_bytes(gosterilen_csv)
                kopya.replace(hedef)
        except OSError as hata:
            durum.set(f"Çalışma hatası. CSV kopyası kaydedilemedi. {hata}")
            return
        durum.set(f"CSV kopyası kaydedildi. {hedef.name}")

    def bildir(tur,veri):
        nonlocal tamamlanan,etkin_ozet
        if tur=="olcum":
            tamamlanan+=1
            ilerleme.configure(value=tamamlanan)
            ad=algoritmalar[veri["ad"]][0]
            ilerleme_yazisi.set(f"{tamamlanan}/{toplam} · {ad} · {veri['cizge']} · "
                                f"Tekrar {veri['tekrar']}/{tekrar_sayisi} · {veri['durum']}")
        elif tur=="ozet":
            etkin_ozet=veri
        elif tur=="hata":
            ozet_yazisi.set(f"Çalışma hatası. {veri}")

    def bitir(kod):
        nonlocal gecici_klasor
        if kod!=0:
            gecici_klasor.cleanup()
            gecici_klasor=None
            if etkin_ozet is not None:
                ozet_yazisi.set(benchmark_ozeti(etkin_ozet))
            if gosterilen_csv is not None:
                kaynak.set("Tablo ve grafikler önceki başarılı deneye ait.")
            elif csv_yolu.is_file():
                kaynak.set("Önceki CSV korundu. Mevcut sonuçları yükleyebilirsin.")
            return
        #iptal veya ölçüm hatasında önceki dosyaya dokunma
        yeni_csv=Path(gecici_klasor.name)/csv_yolu.name
        try:
            sonuclar,ayrintilar=sonuclari_oku(yeni_csv,ayrintili=True)
            veri=yeni_csv.read_bytes()
            yeni_csv.replace(csv_yolu)
            etkin_ozet["gecen_sure"]=time.perf_counter()-etkin_ozet["basla"]
        except (OSError,ValueError,csv.Error) as hata:
            durum.set(f"Çalışma hatası. CSV güncellenemedi. {hata}")
            if gosterilen_csv is not None:
                kaynak.set("tablo ve grafikler önceki başarılı deneye ait")
            return
        finally:
            gecici_klasor.cleanup()
            gecici_klasor=None
        sonuclari_goster(sonuclar,ayrintilar,veri,"tablo ve grafikler yeni ölçümlere ait")
        ozet_yazisi.set(benchmark_ozeti(etkin_ozet))

    def baslat():
        nonlocal gecici_klasor,tamamlanan,etkin_ozet
        try:
            gecici_klasor=TemporaryDirectory(prefix=".benchmark-",dir=proje_klasoru)
        except OSError as hata:
            durum.set(f"çalışma hatası geçici CSV klasörü oluşturulamadı {hata}")
            return
        yeni_csv=Path(gecici_klasor.name)/csv_yolu.name
        if not calistir("benchmark",[str(yeni_csv)],durum,bildir,bitir,iptal):
            gecici_klasor.cleanup()
            gecici_klasor=None
            return
        tamamlanan=0
        etkin_ozet=None
        ilerleme.configure(value=0)
        ilerleme_yazisi.set("ilk çizge hazırlanıyor")
        ozet_yazisi.set("")
        if gosterilen_csv is not None:
            kaynak.set("yeni deney sürüyor tablo ve grafikler önceki başarılı deneye ait")
    baslat_dugmesi=ttk.Button(araclar,text="Benchmarkı çalıştır",command=baslat)
    yukle_dugmesi=ttk.Button(araclar,text="Mevcut sonuçları yükle",command=yukle)
    kaydet_dugmesi=ttk.Button(araclar,text="CSV kaydet",command=csv_kaydet)
    iptal=ttk.Button(araclar,text="İptal et",command=iptal_et,state="disabled")
    for dugme in (baslat_dugmesi,yukle_dugmesi,kaydet_dugmesi,iptal):
        dugme.pack(side="left",padx=(0,6))
    dugmeler.extend((baslat_dugmesi,yukle_dugmesi,kaydet_dugmesi))
