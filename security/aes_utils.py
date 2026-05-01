from cryptography.fernet import Fernet
from config import Config

# Config dosyasından AES anahtarımızı alıp motoru başlatıyoruz
fernet = Fernet(Config.AES_KEY)

def encrypt_data(plain_text):
   
    if not plain_text:
        return ""
    encrypted_bytes = fernet.encrypt(str(plain_text).encode('utf-8'))
    return encrypted_bytes.decode('utf-8')

def decrypt_data(encrypted_text):
   
    if not encrypted_text:
        return ""
    decrypted_bytes = fernet.decrypt(encrypted_text.encode('utf-8'))
    return decrypted_bytes.decode('utf-8')