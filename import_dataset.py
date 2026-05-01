import pandas as pd
from database.mongodb import patients_collection
from security.aes_utils import encrypt_data
from security.hash_utils import generate_hash
from security.rsa_utils import sign_data_hash
def gercek_hastane_verisini_yukle(dosya_yolu):
    print(f" {dosya_yolu} okunuyor, Büyük Veri aktarımı başlıyor...")
    
    try:
        df = pd.read_csv(dosya_yolu)
        toplam = len(df)
        
       
        #her satırı tek tek işleme işi.Ve verisetinde TC kısmı yok bunu oluşturup ekleme yaptım.
        for index, row in df.iterrows():
            sistem_tc = str(10000000000 + index) 
            gercek_isim = str(row['Name'])               #verisetinden burada bilgileri çektim.
            hastalik = str(row['Medical Condition']) 

            # Şifreleme ve Hash
            enc_tc = encrypt_data(sistem_tc)
            enc_isim = encrypt_data(gercek_isim)
            p_hash = generate_hash(f"{sistem_tc}{gercek_isim}{hastalik}")
            rsa_signature = sign_data_hash(p_hash)

            dokuman = {
                "tc_no": enc_tc,
                "isim": enc_isim,
                "hastalik": hastalik,
                "data_hash": p_hash,
                "rsa_signature": rsa_signature
            }

            patients_collection.insert_one(dokuman)

            #1000 kayıtta bir ekrana bilgi göndermek için yazdım
            if (index + 1) % 1000 == 0:
                print(f"🔄 {index + 1}/{toplam} hasta şifrelenerek veritabanına eklendi...")

        print(f"\n✅ MÜKEMMEL BAŞARI! {toplam} adet hasta verisi sisteme aktarıldı.")

    except FileNotFoundError:
        print(f"❌ HATA: '{dosya_yolu}' bulunamadı.")
    except Exception as e:
        print(f"❌ BEKLENMEYEN HATA: {e}")

if __name__ == '__main__':
   
    gercek_hastane_verisini_yukle('data/healthcare_dataset.csv')