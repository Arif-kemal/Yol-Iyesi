import json
from pathlib import Path
from queue import SimpleQueue
import subprocess
import sys
from threading import Thread
def ciktiyi_oku(islem,kuyruk):
    #betik çıktısını okumak pencerenin ana döngüsünü bekletmesin
    with islem.stdout as cikti:
        for satir in cikti:
            kuyruk.put(satir.rstrip())
    kuyruk.put(islem.wait())

def islem_yoneticisi(pencere,proje_klasoru):
    calisan_islem=None
    iptal_edildi=False
    kapanacak=False
    dugmeler=[]
    durumlar={0:"Başarıyla tamamlandı",1:"Bazı testler başarısız",2:"Çalışma hatası",
              None:"İptal edildi"}

    def ciktiyi_goster(kuyruk,durum,bildir,bitir,iptal_dugmesi):
        nonlocal calisan_islem
        while not kuyruk.empty():
            sonuc=kuyruk.get()
            if isinstance(sonuc,int):
                calisan_islem=None
                kod=None if iptal_edildi else sonuc
                durum.set(durumlar.get(kod,"Çalışma hatası"))
                for dugme in dugmeler:
                    dugme.state(["!disabled"])
                iptal_dugmesi.state(["disabled"])
                bitir(kod)
                if kapanacak:
                    pencere.destroy()
                return
            if not iptal_edildi and sonuc.startswith("@"):
                tur,veri=json.loads(sonuc[1:])
                bildir(tur,veri)
        pencere.after(45,ciktiyi_goster,kuyruk,durum,bildir,bitir,iptal_dugmesi)

    def calistir(gorev,ek_argumanlar,durum,bildir,bitir,iptal_dugmesi):
        nonlocal calisan_islem,iptal_edildi
        if calisan_islem is not None:
            return False
        try:
            betik=Path(__file__).resolve()
            komut=[sys.executable,"-B","-u","-X","utf8",str(betik),gorev]+ek_argumanlar
            calisan_islem=subprocess.Popen(
                komut,cwd=proje_klasoru,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                encoding="utf-8",errors="replace"
            )
        except OSError as hata:
            durum.set(f"Çalışma hatası. Betik başlatılamadı. {hata}")
            return False

        iptal_edildi=False
        #aynı anda iki ağır deney çalıştırma
        for dugme in dugmeler:
            dugme.state(["disabled"])
        iptal_dugmesi.state(["!disabled"])
        durum.set("Çalışıyor")
        kuyruk=SimpleQueue()
        Thread(target=ciktiyi_oku,args=(calisan_islem,kuyruk),daemon=True).start()
        pencere.after(45,ciktiyi_goster,kuyruk,durum,bildir,bitir,iptal_dugmesi)
        return True

    def kalan_islemi_durdur(islem):
        if islem.poll() is None:
            islem.kill()
    def iptal_et():
        nonlocal iptal_edildi
        if calisan_islem is not None and not iptal_edildi:
            iptal_edildi=True
            if calisan_islem.poll() is None:
                calisan_islem.terminate()
                pencere.after(1500,kalan_islemi_durdur,calisan_islem)
    def pencereyi_kapat():
        nonlocal kapanacak
        if calisan_islem is None:
            pencere.destroy()
        else:
            kapanacak=True
            iptal_et()
    pencere.protocol("WM_DELETE_WINDOW",pencereyi_kapat)
    return calistir,iptal_et,dugmeler

def gorevi_calistir(gorev,argumanlar):
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
    ozet=None

    def bildir(tur,veri):
        nonlocal ozet
        if tur=="ozet":
            ozet=veri
        print("@"+json.dumps((tur,veri),ensure_ascii=False),flush=True)
    try:
        if gorev=="test":
            from test import testleri_calistir
            return testleri_calistir(bildir=bildir)["cikis_kodu"]
        if gorev=="negatif":
            from negatif_test import negatif_testleri_calistir
            return negatif_testleri_calistir(bildir=bildir)["cikis_kodu"]
        if gorev=="benchmark":
            from benchmark import benchmark_cikis_kodu,performansi_olc
            performansi_olc(argumanlar[0],bildir=bildir)
            return benchmark_cikis_kodu(ozet)
        if gorev=="rota":
            from harita import harita_yukle,rota_hesapla
            cizge,_=harita_yukle()
            baslangic,hedef=map(int,argumanlar)
            sonuc=rota_hesapla(cizge,baslangic,hedef,alternatif_ara=False)
            bildir("rota",sonuc)
            durumlar=[olcum["durum"] for olcum in sonuc["sonuclar"].values()]
            if "ERROR" in durumlar:
                return 2
            return int("FAILED" in durumlar)
        raise ValueError("tanımsız işlemler yapıyorsunuz")
    except Exception as hata:
        bildir("hata",str(hata))
        return 2

if __name__=="__main__":
    raise SystemExit(gorevi_calistir(sys.argv[1],sys.argv[2:]))
