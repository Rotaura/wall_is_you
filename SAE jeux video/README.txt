IUT GUSTAVE EIFFEL CHAMPS SUR MARNE
Département Informatique BUT Informatique - 1ère Année
SAE 1.01: Implémentation d’un besoin client
RAPPORT DE PROJET
Conception et développement du jeu "Wall Is You" :
Une approche inversée du Dungeon Crawler
Problématique : Dans un jeu vidéo classique, le joueur contrôle directement le héros. Le projet "Wall Is You" impose un changement de paradigme : comment modéliser et programmer une interaction indirecte où le joueur incarne l'environnement (le donjon) pour influencer un agent autonome (l'aventurier) ? L'objectif est d'implémenter les règles de déplacement et d'interaction en Python, en assurant la synchronisation entre les tours du joueur et l'intelligence artificielle de l'aventurier.




Présenté par : Yanis ETTER ,Adrien MLYNARZ
Sous la direction de : LABARRE Anthony
Année Universitaire : 2025-2026
Date de rendu : 09/01/2026




-----------------------ORGANISATION DU PROGRAMME-----------------------




Le programme est divisé en plusieurs catégories:
        1) La première contient les imports et les valeurs définies avant le lancement du donjon, tel que:
                -les orientations des caractères ascii,
                -la forme du donjon d'essai,
                -les cases et les zones de clics,
                -la forme de la fenêtre,
                -le nombre de ligne et de colonne,
                -la position de départ de l'aventurier,
                -la position de départ des dragons,
                -la position de départ des trésors,




        2) Ensuite, on a les fonctions regroupés en catégorie:
                -chargement de donjon à partir de fichier,
                -création d’un donjon de manière aléatoire,
                -la logique du donjon(tours de jeu, pivotement des salles, connections des salles, et choix de mouvement possible),
                -la recherche de chemin,
                -l'ajout de pièces,
                -calcul de l'intention,
                -affichage du menu,
                -conversion des salles de True/False en Ascii,
                -dessiner le donjon et afficher l'intention, et les éléments présents,
                -affichage du message de fin de partie,




        3) Enfin, nous avons la boucles principales, responsables pour gérer les clics et les touches du claviers








-----------------------CHOIX TECHNIQUE-----------------------
-Utilisation de variable qui ne change pas pour les valeurs initiales:
        Evite les modules comme copy




-Utilisation de caractère Ascii pour montrer les chemins visibles:
        Manières simples et efficaces de marqué les couloirs 




-Utilisation d’une matrice pour le donjon et les salles avec les entrées marqués de booléens:
        Permet la rotation simples des salles, si True le côté est ouvert, si False fermé




-Rotation simple des cases:
        On décale chaque booléens du tuple vers la droite


-Création du donjon aléatoirement:
        Le donjon est créer en faisant entre l’aventurier et les fantômes, puis en changeant les orientations et ouvertures des murs aux alentours


-Algorithme de recherche par niveau (BFS) pour les chemins les plus rapides:
        Évalue facilement la distance la plus courte simplement en utilisant une file d’attente




-Gestion des événements dans une boucle while pour toujours enregistrer les touches:
        toujours enregistrer le bouton ou les clics
* L'absence de Programmation Orientée Objet (POO) : Une des contraintes majeures du sujet était l'interdiction d'utiliser des Classes, ce qui nous a obligés à adapter notre approche :
1. Changement de paradigme : Au lieu de créer des objets (ex: Aventurier), nous avons dû structurer toutes nos données uniquement avec des listes et des tuples.
2. Rigueur d'indexation : Cette méthode impose une gestion stricte des indices (ex: utiliser aventurier[0] pour la position au lieu d'un attribut nommé), demandant une grande vigilance pour éviter les erreurs.
3. Apprentissage : Bien que déstabilisante au début, cette contrainte nous a permis de maîtriser en profondeur la manipulation directe des structures de données natives de Python.


-----------------------COMPLEXITÉ DU JEU----------------------




Conformément aux attentes techniques du projet, nous avons analysé la complexité des algorithmes critiques de notre moteur de jeu afin de justifier leur performance.
En ce qui concerne l'intelligence artificielle de l'aventurier, nous avons opté pour un algorithme de Recherche de Chemin appelé BFS. C'est la fonction la plus sollicitée du programme puisqu'elle est recalculée à chaque tour. En explorant le graphe des cases accessibles niveau par niveau, cet algorithme présente une complexité temporelle de O(N) dans le pire des cas, où N représente le nombre total de cases (Lignes × Colonnes). Sur des grilles de taille fixe comme les nôtres (5x5 ou 10x10), cette complexité linéaire est négligeable, ce qui nous permet d'assurer une réponse instantanée de l'IA sans ralentir le jeu.
Pour la création des cartes, notre algorithme de Génération Procédurale repose sur une marche aléatoire qui "creuse" le donjon. La complexité de cette étape dépend linéairement de la longueur $L$ du chemin demandé, soit O(L). Nous complétons cette étape par une fonction de garantie d'ouvertures qui parcourt une seule fois l'ensemble du tableau, ajoutant une complexité de O(N). L'ensemble du processus de génération reste donc très performant car il est linéaire par rapport à la taille de la grille, permettant de générer de nouveaux niveaux complexes sans temps de chargement perceptible.
Enfin, l'action principale du joueur, la Rotation des Salles, s'effectue en temps constant, noté O(1). En effet, cette opération consiste simplement en une réaffectation immédiate de quatre valeurs booléennes dans un tuple. Par conséquent, quelle que soit la taille du donjon ou le nombre d'entités présentes, tourner une salle prendra toujours le même temps infime, garantissant une fluidité totale de l'interface utilisateur.








-----------------------PROBLÈMES RENCONTRÉS-----------------------
 Problème d’affichage:
        Au début je n’arrivais pas à afficher les cases au bon endroit, donc j’ai créer la constante tile afin de toujours connaître la taille d’une case et sa position
Problème de caractère:
        J’ai eu du mal à bien faire marcher le choix des caractères ascii, donc j’ai du passer beaucoup de temps à modifier les constantes ascii et la fonction de recherche
        J’ai dû comprendre le fonctionnement du BFS pour faire marcher un bon algorithme d’intention de l’aventurier
       Certain messages devraient s’afficher en haut de l’écran mais ils sont recouverts par le donjon




Feeling personnel sur ce projet : 


        Au-delà du code, ce projet a été une grosse expérience humaine pour nous. Notre binôme avait des niveaux de départ assez différents. Adrien, qui avait déjà un peu d'expérience, a pu proposer une structure solide dès le début. Cela m'a mis a moi (Yanis) un coup de pression , mais c'était une pression positive : ça m’a poussé à me la donné à fond pour comprendre le code et monter en compétence rapidement.
Cette différence de niveau a finalement été une force. On a dû beaucoup communiquer et expliquer les choses. Aujourd'hui, on est fiers de rendre un jeu qui est non seulement fonctionnel, mais qui est aussi beau et surtout, qu'on comprend tous les deux parfaitement.