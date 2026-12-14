"""Use the user's Blender locale, without changing global preferences."""

import bpy

PAIRS = """Create Array|Dizi Oluştur
Select an editable mesh|Düzenlenebilir bir mesh seçin
Selected meshes become sources|Seçili mesh'ler kaynak olur
Active Mesh Only|Yalnızca Etkin Mesh
Convert Legacy Array|Eski Diziyi Dönüştür
Pattern|Desen
Presets|Hazır Ayarlar
Count|Adet
Radius|Yarıçap
Y Radius|Y Yarıçapı
End Radius|Bitiş Yarıçapı
Diameter|Çap
Use Diameter|Çap Kullan
Start Angle|Başlangıç Açısı
Sweep|Yay Açısı
Ellipse Rotation|Elips Dönüşü
Axis|Eksen
Space|Koordinat Sistemi
Center|Merkez
Center Offset|Merkez Kayması
Center Object|Merkez Nesnesi
Clockwise|Saat Yönünde
Alignment|Hizalama
Center & Alignment|Merkez ve Hizalama
Sources|Kaynaklar
Layers|Katmanlar
Transform|Dönüşüm
Variation|Çeşitlilik
Manage Presets|Ayarları Yönet
Show Gizmos|Kontrolleri Göster
Realize Geometry|Geometriye Dönüştür
Duplicate|Çoğalt
Bake…|Dönüştür…
Remove Array|Diziyi Kaldır
Circle|Çember
Arc|Yay
Ellipse|Elips
Helix|Sarmal
Follow Curve|Eğriyi İzle
Forward|İleri
Up|Yukarı
Fixed|Sabit
Orbit|Yörünge
Outward|Dışa
Inward|İçe
Tangent|Teğet
Follow Path|Yolu İzle
Order|Sıralama
Sequential|Sıralı
Alternating|Dönüşümlü
Random|Rastgele
Weighted Random|Ağırlıklı Rastgele
Repeat Group|Grubu Tekrarla
First Point|İlk Nokta
Object Origin|Nesne Merkezi
World Origin|Dünya Merkezi
3D Cursor|3B İmleç
Object|Nesne
Manual|Elle
Resample Cursor|İmleci Yeniden Oku
Keep First Position|İlk Konumu Koru
Placement|Yerleşim
Spacing|Aralık
Gap|Boşluk
Fit|Sığdır
Height|Yükseklik
Height Mode|Yükseklik Türü
Per Step|Adım Başına
Per Turn|Tur Başına
Total|Toplam
Offset|Öteleme
Turns|Tur
Radius Step|Yarıçap Adımı
Count Step|Adet Artışı
Angle Step|Açı Adımı
Height Step|Yükseklik Adımı
Scale Step|Ölçek Artışı
Stagger|Şaşırtmalı
Rotation Offset|Dönüş Farkı
Rotation per Step|Adım Başına Dönüş
Scale|Ölçek
Randomize|Rastgeleleştir
Seed|Tohum
Position Jitter|Konum Sapması
Radius Jitter|Yarıçap Sapması
Angle Jitter|Açı Sapması
Rotation Jitter|Dönüş Sapması
Scale Jitter|Ölçek Sapması
Uniform Scale|Eşit Ölçek
Skip Probability|Atlama Olasılığı
Loop Path|Kapalı Yol
Curve|Eğri
Path Offset|Yol Kayması
Path Distance|Yol Mesafesi
Offset Units|Kayma Birimi
Choose a curve|Bir eğri seçin
Choose a center object|Merkez nesnesi seçin
Choose another mesh|Başka bir mesh seçin
Linked Objects|Bağlantılı Nesneler
Independent Objects|Bağımsız Nesneler
Single Mesh|Tek Mesh
Bake Circular Array|Diziyi Dönüştür
Output|Çıktı
Parent|Üst Nesne
Hide Live Array in Viewport and Render|Canlı Diziyi Görünümde ve Renderda Gizle
Creates a new collection at this frame|Bu karede yeni bir koleksiyon oluşturur
Limit of 10,000 separate objects|En fazla 10.000 ayrı nesne
Check Sources|Kaynakları kontrol edin
Modified node interface|Düğüm arayüzü değişti
Inspect Geometry|Geometriyi İncele
Instances|Örnekler
Unique Meshes|Benzersiz Mesh Sayısı
Total Triangles|Toplam Üçgen
Material Slots|Materyal Yuvaları
Meshes Without UVs|UV'siz Mesh Sayısı
Mirrored Transforms|Aynalanmış Dönüşümler
Import|İçe Aktar
Export|Dışa Aktar"""


def messages():
    return {
        "tr_TR": {
            (context, en): tr
            for line in PAIRS.splitlines()
            for en, tr in [line.split("|")]
            for context in (
                bpy.app.translations.contexts.default,
                bpy.app.translations.contexts.operator_default,
            )
        }
    }
