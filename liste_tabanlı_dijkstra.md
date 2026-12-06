Dijkstra(cizge,baslangic):
    mesafe dizinde ilk değerler sonsuz olsun
    ziyaret dizisi kimse ziyaret edilmediği için false olsun
    mesafe[baslangic]=0  //ilk değer sıfır çünkü kendisinde zaten

    düğüm sayısı kadar tekrarla:
        //en yakın ziyaret edilmemiş düğümü bul
        secilen=en_yakin_dugum(mesafe,ziyaret)

        eğer secilen yoksa:
            döngüyü bitir

        ziyaret[secilen]=True

        //seçilen düğümün komşularını gez
        her komsu ve agirlik için:

            yeni=mesafe[secilen]+agirlik
            //daha kısa bir yol varsa artık yolumuz odur
            eğer yeni<mesafe[komsu]:
                mesafe[komsu]=yeni
    mesafe dizisini döndür

en_yakin_dugum(mesafe,ziyaret):
    minimum=sonsuz
    secilen=-1

    bütün düğümleri sırayla gez:

        //ziyaret edilmemiş ve daha yakın bir düğüm varsa
        eğer ziyaret[i]==False ve mesafe[i]<minimum:
            minimum=mesafe[i]
            secilen=i
    secilen değerini döndür    