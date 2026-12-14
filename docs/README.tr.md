# Circular Array 2.0

[Kurulum paketi](https://github.com/gunduzhan/circular-array/releases/latest) · [Örnek sahneler](../examples) · [Teknik kontroller](quality.md)

## Kurulum

1. Blender 4.5 LTS veya 5.x kullanın. Varsa eski eklentiyi devre dışı bırakın.
2. Sürüm sayfasından **circular_array-2.0.0.zip** dosyasını indirin. Arşivi açmayın.
3. **Edit → Preferences → Add-ons → Install from Disk** üzerinden ZIP'i seçip eklentiyi etkinleştirin.
4. Nesne modunda bir mesh seçin. **F3 → Circular Array** ile oluşturun. **N → Circular Array** panelinden düzenleyin.

Arayüz Blender'ın dilini izler. Örnekler Blender 5.3 ile kaydedildi. Zaman çizelgesinde 25. kare bitmiş deseni gösterir.

## İlk model

Bir cıvata seçin. Adedi 8, yarıçapı 2 yapın. Katmanlar bölümünde katman sayısını 3, adet artışını 8, yarıçap adımını 1 olarak ayarlayın. Şaşırtmalı yerleşimi açın. Üç sırada toplam 48 cıvata oluşur.

- **Merkez** için bir Empty seçip İlk Konumu Koru seçeneğini açın. Kaynak origin'i değişmeden ilk nokta sabit kalır. Yörünge hizalaması parçaları merkezle birlikte döndürür.
- **Sarmal** için tur sayısını ve yüksekliği değiştirin. Yüksekliği tur başına veya toplam değer olarak girebilirsiniz.
- **Eğri** için bir eğri ve bir mesh seçin. Mesh etkin nesne olsun. Kapalı eğrilerde Kapalı Yol seçeneğini kullanın.
- **Kaynaklar** en fazla sekiz mesh kabul eder. Etkin mesh ilk sıradadır. Diğerleri isim sırasıyla eklenir. Ek kaynaklar sahnede kalır. Gerekiyorsa render görünürlüğünü ayrıca kapatın.
- **Hazır Ayarlar** menüsünde 16 desen bulunur. Artı düğmesi ile kendi ayarınızı kaydedin. JSON içe ve dışa aktarma Ayarları Yönet bölümündedir.

## Oyun ve üretim çıktısı

Geometriyi İncele ile toplam üçgenleri, benzersiz mesh sayısını, materyal yuvalarını, UV'siz mesh'leri ve aynalanmış dönüşümleri denetleyin. UV kontrolü yalnızca katmanın varlığını sınar.

Dönüştürmeden önce Circular Array'i modifier listesinin sonuna taşıyın. Bağlantılı Nesneler aynı mesh verisini paylaşır. Bağımsız Nesneler tek tek düzenlenebilir. Tek Mesh tüm düzeni birleştirir. Her çıktı yeni bir koleksiyona eklenir. Canlı düzeni gizlemezseniz iki sürüm üst üste görünür.

Oyun motoruna aktarırken yalnızca çıktı koleksiyonundaki nesneleri seçin. Paylaşılan mesh verisinin oyun motorunda nasıl işlendiğini ayrıca doğrulayın.

## Sınırlar ve eski projeler

Canlı düzenin üst sınırı 100.000 noktadır. Katmanlara eşit üst sınır ayrılır. Ayrı nesnelere dönüştürme 10.000 nesneyle sınırlıdır. Sığdır seçeneği aktif kaynağın sınır kutusunu kullanır. Çakışmasız sonuç garanti etmez.

v1 dosyalarının yedeğini alın. Kaynak mesh'i seçip Eski Diziyi Dönüştür komutunu kullanın. Eski nesneler korunur. v1 ayarları sahne başına kaydettiği için merkez, yükseklik ve dönüşleri kontrol edin. Eski Python presetlerinin yalnızca sabit değer atamaları okunur.

[İngilizce ayrıntılı kullanım kılavuzu](guide.md)
