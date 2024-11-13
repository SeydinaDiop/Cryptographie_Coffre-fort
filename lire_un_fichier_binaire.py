#ecrire du texte dans le fichier
with open('fichier.txt','w') as fichier:
    fichier.write('je suis Marieme')

    #lire le fichier et afficher le contenu en binaire
with open('fichier.txt','rb') as fichier:
   contenu_binaire=fichier.read()
   print("contenu en binaire:")
   for byte in contenu_binaire:
      #converte chaque octect en une chaine de 8bits
      bits = format(byte, '08b')
      #afficher chaque sequence avec un espace entre les octets
      print(bits, end=' ')
#ajout d'un saut de ligne
print()
