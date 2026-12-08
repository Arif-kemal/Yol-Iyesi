#bu en sevdiğim ve kullanışlı olan algoritma
Bellman_Ford(cizge,baslangic):

    mesafe dizisini sonsuz ile doldur
    mesafe[baslangic]=0
    düğüm sayısının bir eksiği kadar tekrarla:
        //bütün düğümleri gez
        her dugum için:

            //düğümün bütün komşularını gez
            her komsu ve agirlik için:

                yeni=mesafe[dugum]+agirlik

                //daha kısa bir yol varsa güncelle
                eğer yeni<mesafe[komsu]:
                    mesafe[komsu]=yeni
    //negatif döngü kontrolü
    her dugum için:
        her komsu ve agirlik için:

            eğer mesafe[dugum]+agirlik<mesafe[komsu]:
                "Negatif döngü var" döndür

    mesafe dizisini döndür