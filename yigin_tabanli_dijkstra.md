Dijkstra_yigin(cizge,baslangic):

    mesafe dizisini sonsuz ile doldur
    mesafe[baslangic]=0
    bos bir min_yigin oluştur

    yigina_ekle(0,baslangic)

    yığın boş olmadığı sürece:

        //en yakın düğümü yığından çıkar
        uzaklik,secilen=yigindan_cikar()

        //eski ve geçersiz mesafe kayıtlarını atla
        eğer uzaklik>mesafe[secilen]:
            sonraki tura geç

        //seçilen düğümün komşularını gez
        her komsu ve agirlik için:

            yeni=mesafe[secilen]+agirlik

            //daha kısa bir yol varsa güncelle
            eğer yeni<mesafe[komsu]:
                mesafe[komsu]=yeni
                yigina_ekle(yeni,komsu)
    mesafe dizisini döndür