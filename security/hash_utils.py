import hashlib

def generate_hash(data_string):
    """
   
    Veride tek bir harf bile değişse bu özet tamamen farklı bir sonuca dönüşür.
    """
    if not data_string:
        return ""
    
    return hashlib.sha256(str(data_string).encode('utf-8')).hexdigest()