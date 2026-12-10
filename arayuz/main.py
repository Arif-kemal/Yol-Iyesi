from functools import partial
from pathlib import Path
from queue import SimpleQueue
import subprocess
import sys
from threading import Thread
import tkinter as tk
from tkinter import font,ttk

def stili_ayarla(pencere):
    stil=ttk.Style(pencere)
    stil.theme_use("clam")
    gezinme_rengi="#eceff2"
    kenar_rengi="#d4dae1"
    beyaz="#ffffff"
    yazi_ailesi=font.nametofont("TkDefaultFont",root=pencere).actual("family")
    sekme_boslugu=(16,8)
    stil.configure("Yol.TNotebook",background=gezinme_rengi,
                   bordercolor=kenar_rengi,borderwidth=0,tabmargins=(12,8,12,0))
    stil.configure("Yol.TNotebook.Tab",background=gezinme_rengi,
                   foreground="#252a31",font=(yazi_ailesi,11),
                   padding=sekme_boslugu,bordercolor=kenar_rengi,borderwidth=0)
    stil.map("Yol.TNotebook.Tab",
             background=[("selected",beyaz),("active","#e0e5ea")],
             padding=[("selected",sekme_boslugu)])
    stil.configure("Sayfa.TFrame",background=beyaz)

def ciktiyi_oku(islem,kuyruk):
    #betiğin çıktıını beklerken penceri kilitlemek yerine belritiyor bu kod kısımı tam bir şahaeser
    with islem.stdout as cikti:
        for satir in cikti:
            kuyruk.put(satir)
    kuyruk.put(islem.wait())

def sekmeleri_olustur(pencere):#burda standart kodları kullandım
    sekmeler=ttk.Notebook(pencere,style="Yol.TNotebook")
    # pack sekmeleri ve sayfa alanını pencereyle birlikte genişletir
    sekmeler.pack(fill="both",expand=True)
    proje_klasoru=Path(__file__).resolve().parent.parent
    calisan_islem=None
    dugmeler=[]

    def ciktiyi_goster(kuyruk,metin,durum):
        nonlocal calisan_islem
        satirlar=[]
        cikis_kodu=None
        while not kuyruk.empty():
            sonuc=kuyruk.get()
            if isinstance(sonuc,int):
                cikis_kodu=sonuc
                break
            satirlar.append(sonuc)
        if satirlar:
            #tkyı pencereler içinde günceller burasıda benim aldığım bir hata sonucu ekledim
            metin.configure(state="normal")
            metin.insert("end","".join(satirlar))
            metin.see("end")
            metin.configure(state="disabled")
        if cikis_kodu is None:
            pencere.after(50,ciktiyi_goster,kuyruk,metin,durum)
            return
        calisan_islem=None
        for dugme in dugmeler:
            dugme.configure(state="normal")
        if cikis_kodu==0:
            durum.set("Çalıştırma tamamlandı.")
        else:
            durum.set(f"Betik hata ile sonlandı (çıkış kodu {cikis_kodu}).")

    def calistir(betik,metin,durum):
        nonlocal calisan_islem
        try:
            calisan_islem=subprocess.Popen(
                [sys.executable,"-B","-X","utf8","-u",betik],cwd=proje_klasoru,
                stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding="utf-8",errors="replace"
            )
        except OSError as hata:
            durum.set(f"Betik başlatılamadı. {hata}")
            return
        #ölçümler senkron çalışsın
        for dugme in dugmeler:
            dugme.configure(state="disabled")
        metin.configure(state="normal")
        metin.delete("1.0","end")
        metin.configure(state="disabled")
        durum.set("Çalışıyor…")
        kuyruk=SimpleQueue()
        Thread(target=ciktiyi_oku,args=(calisan_islem,kuyruk),daemon=True).start()
        pencere.after(50,ciktiyi_goster,kuyruk,metin,durum)

    def pencereyi_kapat():
        if calisan_islem is not None and calisan_islem.poll() is None:
            calisan_islem.terminate()
        pencere.destroy()

    #burdada her sayfa için yazdığım kodları bağlıyorum
    sayfalar=[("Testler","test.py","Testleri çalıştır"),
              ("Benchmark","benchmark.py","Benchmarkı çalıştır"),
              ("Negatif Testler","negatif_test.py","Negatif testleri çalıştır"),
              ("Bursa","harita.py","Bursa rotalarını hesapla")]
    for ad,betik,dugme_yazisi in sayfalar:
        sayfa=ttk.Frame(sekmeler,style="Sayfa.TFrame",padding=16)
        sekmeler.add(sayfa,text=ad)
        araclar=ttk.Frame(sayfa,style="Sayfa.TFrame")
        araclar.pack(fill="x",pady=(0,12))
        cikti=ttk.Frame(sayfa,style="Sayfa.TFrame")
        cikti.pack(fill="both",expand=True)
        kaydirma=ttk.Scrollbar(cikti,orient="vertical")
        kaydirma.pack(side="right",fill="y")
        metin=tk.Text(cikti,wrap="word",state="disabled",font="TkFixedFont",
                      background="white",padx=8,pady=8,yscrollcommand=kaydirma.set)
        metin.pack(side="left",fill="both",expand=True)
        kaydirma.configure(command=metin.yview)
        durum=tk.StringVar(master=pencere)
        dugme=ttk.Button(araclar,text=dugme_yazisi,command=partial(calistir,betik,metin,durum))
        dugme.pack(side="left")
        dugmeler.append(dugme)
        ttk.Label(araclar,textvariable=durum,background="white").pack(side="left",padx=12)
    sekmeler.enable_traversal()
    pencere.protocol("WM_DELETE_WINDOW",pencereyi_kapat)

def uygulamayi_baslat():
    pencere=tk.Tk()
    genislik=1100
    yukseklik=700
    pencere.title("Yol İyesi")
    pencere.geometry(f"{genislik}x{yukseklik}")
    pencere.minsize(850,550)
    pencere.resizable(True,True)
    pencere.configure(background="#ffffff")
    stili_ayarla(pencere)
    sekmeleri_olustur(pencere)
    pencere.mainloop()
if __name__=="__main__":
    uygulamayi_baslat()
