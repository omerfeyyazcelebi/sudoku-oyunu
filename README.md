# sudoku-oyunu
Python ile geliştirilmiş Sudoku oyunu: tkinter arayüzü, konsol modu, 3 zorluk seviyesi, ipucu ve hata kontrolü. 

1. PROJE NE İŞE YARIYOR?

Bu projede Python programlama diliyle bir Sudoku oyunu geliştirdim. Sudoku, 9x9'luk bir tahtada her satırın, her sütunun ve her 3x3'lük kutunun 1'den 9'a kadar olan sayıları birer kez içermesi gereken bir mantık oyunudur. Geliştirdiğim program bu oyunu bilgisayarda oynanabilir hâle getiriyor.

Program her çalıştığında rastgele yeni bir bulmaca üretiyor. Ürettiği bulmacanın yalnızca bir çözümü olduğundan emin oluyor, yani oyuncunun karşısına "birden fazla doğru cevabı olan" ya da çözümsüz bir bulmaca çıkmıyor. Kolay, orta ve zor olmak üzere üç zorluk seviyesi var. Oyuncu bir süre sayacıyla oynayabiliyor, takıldığında ipucu isteyebiliyor, yanlış yaptığı hücreleri kontrol ettirebiliyor, yaptığı hamleyi geri alabiliyor ve istediğinde çözümü görebiliyor.

Oyunun iki farklı arayüzü var. Ekranı olan bir bilgisayarda fare ve klavyeyle oynanan renkli bir pencere açılıyor. Google Colab gibi ekranı olmayan ortamlarda ise program bunu kendisi fark edip yazı tabanlı (konsol) arayüze geçiyor.

Bu proje bana pratik anlamda şunları sağladı:
- Bir problemi (Sudoku üretmek ve çözmek) adım adım parçalara ayırıp kodlamayı gösterdi.
- Döngüler, fonksiyonlar, listeler (9x9'luk iç içe listeler), koşullar ve sınıflar gibi derste öğrendiğim temel konuların gerçek bir üründe nasıl bir araya geldiğini gösterdi.
- Geri izleme (backtracking) gibi önemli bir algoritma fikriyle tanışmamı sağladı. Program bir sayıyı deniyor, ilerleyemezse geri dönüp başka sayı deniyor. Hem bulmacayı çözmek hem de rastgele bir tahta üretmek için aynı fikri kullanıyor.
- Kullanıcıyla etkileşen bir programın (düğmeler, fare tıklaması, klavye girişi) nasıl yazıldığını gösterdi.
- Bir projeyi GitHub'a yükleyip başkalarının indirip çalıştırabileceği bir hâle getirmeyi öğretti.

2. YAPAY ZEKADAN NASIL YARARLANDIM?

Projeyi geliştirirken yapay zeka aracı olarak Claude'u kullandım. Süreci aşağıdaki aşamalarda yönettim.

a) Ödevi anlama ve fikir bulma
Önce hocamın ödev duyurusunu yapay zekaya verdim ve ne istendiğini özetlemesini istedim. Böylece teslim tarihini, GitHub deposunun herkese açık olması gerektiğini, README dosyasında neler yazması gerektiğini ve e-posta formatını net olarak öğrendim. Ardından giriş seviyesine uygun proje fikirleri sordum. Yapılacaklar listesi, adam asmaca, quiz uygulaması gibi örnekler arasından Sudoku oyununu seçtim.

b) Kodun yazılması
Seçtiğim konuyu söyleyip Sudoku oyununun Python kodunu istedim. Yapay zeka bulmaca üreten ve çözen kısmı, pencereli arayüzü ve oyun özelliklerini içeren kodu yazdı. Kodu bana vermeden önce çalıştırıp denedi. Üç zorluk seviyesinde de bulmacaların tek çözümlü olduğunu ve çözücünün doğru çalıştığını kontrol etti. Bu, yazılan kodun sadece "görünüşte" değil gerçekten çalıştığını bilmemi sağladı.

c) Hata ayıklama
Kodu Google Colab'da çalıştırdığımda "TclError: no display name and no $DISPLAY environment variable" hatasıyla karşılaştım. Hata mesajının ekran görüntüsünü yapay zekaya gösterdim. Hatanın nedenini bana açıkladı: Colab internet üzerindeki bir sunucuda çalıştığı için bir ekranı yok ve pencere açan tkinter kütüphanesi burada çalışamıyor. Çözüm olarak kodu düzenledi. Artık program önce pencere açmayı deniyor, açamazsa otomatik olarak yazı tabanlı oyuna geçiyor. Bu düzeltmeyi de test edip doğruladı. Bu aşama bana, hata mesajını okumanın ve olduğu gibi paylaşmanın sorunu çözmede ne kadar işe yaradığını gösterdi.

