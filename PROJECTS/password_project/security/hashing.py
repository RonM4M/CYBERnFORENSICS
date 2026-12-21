import hashlib

def generate_hash(password):
    h=hashlib.sha256(password.encode()).hexdigest()
    return h

passw=input("Enter a password: ")
m=generate_hash(passw)
print(f"the hash is {m}")