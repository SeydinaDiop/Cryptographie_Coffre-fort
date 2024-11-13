import numpy as np
n=10
alea = np.random.randint(0, 2, size=n, dtype=np.uint8)
print(f"Sequence de {n} bits aléatoires: {alea}")
#on genere une cle de chiffrement de la meme longueur
key = np.random.randint(0, 2, size=n, dtype=np.uint8)
print(f"cle de chiffrement: {key}")
chiffr=np.bitwise_xor(alea,key)
print(f"sequence chiffree: {chiffr}")
#verification 
dechiffr=np.bitwise_xor(chiffr,key)
print(f"sequence dechiffree: {dechiffr}")