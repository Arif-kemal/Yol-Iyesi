from pathlib import Path
import sys
import tkinter as tk
from tkinter import font,ttk

proje_klasoru=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(proje_klasoru))

from islem import islem_yoneticisi
from test_ekrani import dogruluk_ekrani,negatif_ekrani
from benchmark_ekrani import benchmark_ekrani
from bursa_ekrani import bursa_ekrani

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
    stil.configure("TLabel",background=beyaz)
    stil.configure("TCheckbutton",background=beyaz)

def sekmeleri_olustur(pencere):#burda standart kodları kullandım
    sekmeler=ttk.Notebook(pencere,style="Yol.TNotebook")
    #pack sekmeleri ve sayfa alanını pencereyle birlikte genişletir
    sekmeler.pack(fill="both",expand=True)
    calistir,iptal_et,dugmeler=islem_yoneticisi(pencere,proje_klasoru)
    sayfalar=(("Testler",dogruluk_ekrani),("Benchmark",benchmark_ekrani),
              ("Negatif Testler",negatif_ekrani),("Bursa",bursa_ekrani))
    #burdada her sayfa için yazdığım kodları bağlıyorum
    for ad,ekrani_kur in sayfalar:
        sayfa=ttk.Frame(sekmeler,style="Sayfa.TFrame",padding=12)
        sekmeler.add(sayfa,text=ad)
        ekrani_kur(sayfa,calistir,iptal_et,dugmeler,proje_klasoru)
    sekmeler.enable_traversal()

def uygulamayi_baslat():
    try:
        pencere=tk.Tk()
    except tk.TclError:
        print("Çalışma hatası. Tkinter grafik oturumuna bağlanamadı.",file=sys.stderr)
        raise SystemExit(2)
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
