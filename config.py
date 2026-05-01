#import os

#class Config:
    # Flask Session (Oturum) Güvenliği İçin (Web Güvenliği)
   # SECRET_KEY = 'kugsap-cok-gizli-anahtar'
    
    # MongoDB Bağlantı Adresimiz
   # MONGO_URI = "mongodb://localhost:27017/"
    #DB_NAME = "kugsap_db"
    
    # AES-256 Şifreleme Anahtarımız ( Simetrik Şifreleme)
    #AES_KEY = b'vS-D_k3xL_g_2oY5rD3n_W8pB9xJ4tM6uQ1zA7yE0cM='


import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    MONGO_URI = os.getenv("MONGO_URI")
    DB_NAME = os.getenv("DB_NAME")

    AES_KEY = os.getenv("AES_KEY").encode()