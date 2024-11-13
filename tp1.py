# implementer l'algorithme d'euclide pour calculer le pgcd de deux entiers
def pgcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a
a= int(input("Entrez le premier nombre : "))
b = int(input("Entrez le deuxième nombre : "))

print(f"Le PGCD de {a} et {b} est {pgcd(a, b)}")