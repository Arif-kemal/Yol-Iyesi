import math
import tkinter as tk
from tkinter import ttk
from negatif_test import dijkstra_uyarisi,negatif_ozeti
from test import algoritma_adlari,dogruluk_ozeti

durum_renkleri={"PASSED":"#17613b","FAILED":"#a12527","ERROR":"#925007","Atlandı":"#646b74"}

def tablo_olustur(ebeveyn,sutunlar,yukseklik,genisle=False):
    cerceve=ttk.Frame(ebeveyn,style="Sayfa.TFrame")
    cerceve.pack(fill="both",expand=genisle)
    kolonlar=[ad for ad,_ in sutunlar]
    tablo=ttk.Treeview(cerceve,columns=kolonlar,show="headings",height=yukseklik,selectmode="browse")
    kaydirma=ttk.Scrollbar(cerceve,orient="vertical",command=tablo.yview)
    tablo.configure(yscrollcommand=kaydirma.set)
    kaydirma.pack(side="right",fill="y")
    tablo.pack(side="left",fill="both",expand=True)
    for ad,genislik in sutunlar:
        tablo.heading(ad,text=ad)
        tablo.column(ad,width=genislik,minwidth=45,anchor="center")
    for durum,renk in durum_renkleri.items():
        tablo.tag_configure(durum,foreground=renk)
    return tablo

def tabloyu_temizle(tablo):
    tablo.delete(*tablo.get_children())

def mesafeyi_yaz(mesafe):
    if mesafe==math.inf:
        return "∞"
    if mesafe is None:
        return "—"
    if type(mesafe) not in (int,float) or mesafe!=mesafe:
        return "Geçersiz"
    return str(mesafe)

def dogruluk_ekrani(sayfa,calistir,iptal_et,dugmeler,_):
    durum=tk.StringVar(master=sayfa,value="Hazır")
    ozet=tk.StringVar(master=sayfa)
    ayrinti=tk.StringVar(master=sayfa)
    yalnizca_farklar=tk.BooleanVar(master=sayfa,value=True)
    sonuclar={}
    araclar=ttk.Frame(sayfa,style="Sayfa.TFrame")
    araclar.pack(fill="x",pady=(0,8))
    ttk.Label(sayfa,textvariable=ozet,justify="left").pack(side="bottom",anchor="w",pady=(6,0))

    tablo=tablo_olustur(sayfa,[("Test",60),("Çizge",85),("V",65),("E",75),("Başlangıç",85),
                            ("Dizi Dijkstra",110),("Yığın Dijkstra",110),("Bellman-Ford",110)],8,True)

    def ayrintiyi_goster(_olay=None):
        tabloyu_temizle(ayrinti_tablosu)
        secim=tablo.selection()
        if not secim:
            ayrinti.set("")
            return
        test=sonuclar[secim[0]]
        uyari=[test["uyari"]] if test["uyari"] else []
        for ad,sonuc in zip(algoritma_adlari,test["sonuclar"]):
            if sonuc["ayrinti"] and sonuc["ayrinti"]!="NetworkX referansı geçersiz veya alınamadı.":
                uyari.append(f"{ad}: {sonuc['ayrinti']}")
        ayrinti.set("  ".join(uyari))
        beklenen=test["beklenen"]
        #mesafeleri yalnızca seçilen test için tabloya ekle
        for dugum in range(test["v"]):
            referans=beklenen[dugum] if beklenen is not None else None
            degerler=[]
            for sonuc in test["sonuclar"]:
                mesafeler=sonuc["mesafeler"]
                deger=mesafeler[dugum] if dugum<len(mesafeler) else None
                degerler.append(deger)
            fark=beklenen is not None and any(
                type(deger) not in (int,float) or deger!=referans for deger in degerler
            )
            if yalnizca_farklar.get() and not fark:
                continue
            satir=[dugum,mesafeyi_yaz(referans)]
            satir.extend(mesafeyi_yaz(deger) for deger in degerler)
            ayrinti_tablosu.insert("","end",values=satir,tags=("FAILED",) if fark else ())

    ttk.Checkbutton(sayfa,text="Yalnızca farklı sonuçları göster",variable=yalnizca_farklar,
                    command=ayrintiyi_goster).pack(anchor="w",pady=(8,2))
    ttk.Label(sayfa,textvariable=ayrinti,foreground="#925007",wraplength=780).pack(anchor="w")
    ayrinti_tablosu=tablo_olustur(sayfa,[("Düğüm",75),("Beklenen",120),("Dizi",120),
                                     ("Yığın",120),("Bellman-Ford",120)],5,True)
    tablo.bind("<<TreeviewSelect>>",ayrintiyi_goster)

    def bildir(tur,veri):
        if tur=="ozet":
            ozet.set(dogruluk_ozeti(veri))
        elif tur=="hata":
            ozet.set(f"Çalışma hatası. {veri}")
        elif tur=="test":
            kimlik=str(veri["no"])
            sonuclar[kimlik]=veri
            durumlar=[sonuc["durum"] for sonuc in veri["sonuclar"]]
            satir_durumu="PASSED"
            if "ERROR" in durumlar:
                satir_durumu="ERROR"
            elif "FAILED" in durumlar:
                satir_durumu="FAILED"
            cizge="Seyrek" if veri["tur"]=="seyrek" else "Yoğun"
            satir=[veri["no"],cizge,veri["v"],veri["e"],veri["baslangic"]]+durumlar
            tablo.insert("","end",iid=kimlik,values=satir,tags=(satir_durumu,))

    def baslat():
        if calistir("test",[],durum,bildir,bitir,iptal):
            sonuclar.clear()
            tabloyu_temizle(tablo)
            tabloyu_temizle(ayrinti_tablosu)
            ayrinti.set("")
            ozet.set("")

    def bitir(kod):
        if kod is None:
            ozet.set(f"İptal edilmeden önce {len(sonuclar)} test tamamlandı.")
        elif kod!=0 and not tablo.selection():
            for kimlik,veri in sonuclar.items():
                if any(sonuc["durum"]!="PASSED" for sonuc in veri["sonuclar"]):
                    tablo.selection_set(kimlik)
                    tablo.see(kimlik)
                    break

    dugme=ttk.Button(araclar,text="Testleri çalıştır",command=baslat)
    dugme.pack(side="left")
    dugmeler.append(dugme)
    iptal=ttk.Button(araclar,text="İptal et",command=iptal_et,state="disabled")
    iptal.pack(side="left",padx=6)
    ttk.Label(araclar,textvariable=durum).pack(side="left",padx=6)

def negatif_ekrani(sayfa,calistir,iptal_et,dugmeler,_):
    durum=tk.StringVar(master=sayfa,value="Hazır")
    ozet=tk.StringVar(master=sayfa)
    ayrinti=tk.StringVar(master=sayfa)
    araclar=ttk.Frame(sayfa,style="Sayfa.TFrame")
    araclar.pack(fill="x",pady=(0,8))
    ttk.Label(sayfa,textvariable=ozet,justify="left").pack(side="bottom",anchor="w")
    ttk.Label(sayfa,text=dijkstra_uyarisi,wraplength=760).pack(anchor="w",pady=(0,8))
    tablo=tablo_olustur(sayfa,[("Test",110),("Algoritma",110),("Beklenen",115),("Bulunan",210),
                            ("Durum",65),("Açıklama",165)],12,True)
    ttk.Label(sayfa,textvariable=ayrinti,wraplength=760,foreground="#925007").pack(anchor="w",pady=6)
    aciklamalar={}
    sinirli_satir=None

    def ayrintiyi_goster(_olay=None):
        secim=tablo.selection()
        ayrinti.set(aciklamalar.get(secim[0],"") if secim else "")

    tablo.bind("<<TreeviewSelect>>",ayrintiyi_goster)

    def bildir(tur,veri):
        nonlocal sinirli_satir
        if tur=="ozet":
            ozet.set(negatif_ozeti(veri))
        elif tur=="hata":
            ozet.set(f"Çalışma hatası. {veri}")
        elif tur=="negatif":
            kisa=veri["aciklama"]
            if kisa.startswith("Beklenen algoritma sınırlaması"):
                kisa="Beklenen algoritma sınırlaması"
            elif veri["durum"]=="Atlandı":
                kisa="Negatif ağırlık"
            satir=(f"{veri['tur']} {veri['no']}",veri["ad"],veri["beklenen"],
                   veri["bulunan"],veri["durum"],kisa)
            kimlik=tablo.insert("","end",values=satir,tags=(veri["durum"],))
            aciklamalar[kimlik]=(f"Beklenen: {veri['beklenen']}    Bulunan: {veri['bulunan']}    "
                                 f"Durum: {veri['durum']}\n{veri['aciklama']}").strip()
            if kisa=="Beklenen algoritma sınırlaması":
                sinirli_satir=kimlik

    def baslat():
        nonlocal sinirli_satir
        if calistir("negatif",[],durum,bildir,bitir,iptal):
            tabloyu_temizle(tablo)
            aciklamalar.clear()
            sinirli_satir=None
            ayrinti.set("")
            ozet.set("")

    def bitir(kod):
        if kod is not None and sinirli_satir and not tablo.selection():
            tablo.selection_set(sinirli_satir)
            tablo.see(sinirli_satir)

    dugme=ttk.Button(araclar,text="Negatif testleri çalıştır",command=baslat)
    dugme.pack(side="left")
    dugmeler.append(dugme)
    iptal=ttk.Button(araclar,text="İptal et",command=iptal_et,state="disabled")
    iptal.pack(side="left",padx=6)
    ttk.Label(araclar,textvariable=durum).pack(side="left",padx=6)
