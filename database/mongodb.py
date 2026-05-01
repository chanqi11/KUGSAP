from pymongo import MongoClient
from config import Config

# 1. Config dosyasındaki MONGO_URI kullanarak MongoDB sunucusuna bağlanıyoruz
try:
    # serverSelectionTimeoutMS: Sunucuya bağlanamazsa 5 saniye içinde pes etmesini sağlar
    client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
    
    # Bağlantıyı test etmek için bir ping atıyoruz
    client.admin.command('ping')
    print("✅ MongoDB bağlantısı BAŞARILI!")
except Exception as e:
    print(f"❌ MongoDB bağlantı HATASI: {e}")
    # Hata durumunda programın çökmemesi için boş bir client nesnesi oluşturulabilir 
    # veya hata yönetimi stratejinize göre burada bir işlem yapılabilir.

# 2. Veritabanımızı seçiyoruz (Config dosyasındaki DB_NAME: kugsap_db)
db = client[Config.DB_NAME]



# Hasta kayıtlarının tutulduğu koleksiyon
patients_collection = db["patients"]

# Yetkili kullanıcıların  tutulduğu koleksiyon
users_collection = db["users"]