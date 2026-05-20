#--------------------- IMPORT ------------------------
from fltk import *
import random
import os

#==========================================================
#                CHARGEMENT PAR FICHIER
#==========================================================

#afin de pouvoir mettre l'ascii dans un fichier
CHAR_TO_SALLE = {
    '╬': (True, True, True, True),

    '╦': (False, True, True, True),
    '╣': (True, False, True, True),
    '╩': (True, True, False, True),
    '╠': (True, True, True, False),

    '═': (False, True, False, True),
    '║': (True, False, True, False),

    '╝': (True, True, False, False),
    '╗': (False, True, True, False),
    '╔': (False, False, True, True),
    '╚': (True, False, False, True),

    '╨': (True, False, False, False),
    '╞': (False, True, False, False),
    '╥': (False, False, True, False),
    '╡': (False, False, False, True),
}


def sauvegarder_partie(nom_fichier):
    with open(nom_fichier, 'w', encoding='utf-8') as f:
        
        #écrit donjon au dessus de la carte
        f.write("# DONJON\n")
        #pour chaque ligne écrit les charactères ascii
        for ligne in donjon:
            f.write("".join(get_char(cell) for cell in ligne) + "\n")
        
        #écrit aventurier
        f.write("\n# AVENTURIER\n")
        #écrit la position de l'aventurier
        l, c = AVENTURIER[0]
        f.write(f"A {l} {c} {AVENTURIER[1]}\n")
        
        #écrit dragons
        f.write("\n# DRAGONS\n")
        #Pour chaque dragon écrit note la position et le niveau
        for (pos, niv) in DRAGONS:
            f.write(f"D {pos[0]} {pos[1]} {niv}\n")
        
        #écrit pièces
        f.write("\n# PIECES\n")
        # écrit la position des pièces
        for l, c in PIECES:
            f.write(f"P {l} {c}\n")


def charger_partie(nom_fichier):
    global donjon, AVENTURIER, DRAGONS, PIECES

    with open(nom_fichier, 'r', encoding='utf-8') as f:
        # 
        lignes = [l.strip() for l in f if l.strip() and not l.startswith('#')]
        
        # initialisation des données
        donjon = []
        DRAGONS = []
        PIECES = []

        
        i = 0
        # les lignes d'ascii sont remplacé par les tuples 
        while not lignes[i].startswith(('A', 'D', 'P')):
            donjon.append([CHAR_TO_SALLE[c] for c in lignes[i]])
            i += 1     
        
        while i < len(lignes):
            parts = lignes[i].split()
            # Aventurier
            if parts[0] == 'A':
                AVENTURIER = [(int(parts[1]), int(parts[2])), int(parts[3])]
            # Dragons
            elif parts[0] == 'D':
                DRAGONS.append([(int(parts[1]), int(parts[2])), int(parts[3])])
            # Pièces
            elif parts[0] == 'P':
                PIECES.append((int(parts[1]), int(parts[2])))
            i += 1



# initialisation des données à partir d'un fichier
def charger_donjon(fichier):
    donjon = []
    aventurier = None
    dragons = []
    pieces = []
    
    #read fichier, retire les saut à la ligne, utf-8 sinon on peut pas lire les charactères ascii
    with open(fichier, 'r', encoding='utf-8') as f:
        # donne une listz de chaques lignes du fichiers
        lignes = [ligne.rstrip('\n') for ligne in f if ligne.strip()]

    # Séparer carte et entités
    i = 0
    # si la ligne que l'on étudie n'est pas aventurier ou dragon
    while i < len(lignes) and lignes[i][0] not in "AD":
        ligne = lignes[i]
        # Transforme l'ascii en tuples de booléens
        donjon.append([CHAR_TO_SALLE[c] for c in ligne])
        i += 1

    # Lire les entités
    while i < len(lignes):
        # lit individuellement les données d'entités
        parts = lignes[i].split()
        # soit l'aventurier
        if parts[0] == 'A':
            # ligne et colonne
            l, c = int(parts[1]), int(parts[2])
            # niveau de base = 1
            aventurier = [(l, c), 1]
        # soit le dragon
        elif parts[0] == 'D':
            # ligne colone et niveau
            l, c, n = int(parts[1]), int(parts[2]), int(parts[3])
            dragons.append([(l, c), n])
        i += 1

    return donjon, aventurier, dragons, pieces



#==========================================================
#              CREATION D'UN DONJON ALEATOIRE
#==========================================================

#D'abord on crée un donjon vide

def creer_donjon_vide(lignes, colonnes):
    return [[(False, False, False, False) for _ in range(colonnes)] for _ in range(lignes)]

#On part de l’aventurier et on avance aléatoirement.

def creuser_chemin(donjon, start, longueur_min=15):
    lig, col = start
    chemin = [(lig, col)]
    visites = {start} # On garde trace des cases visitées pour éviter de tourner en rond

    directions = [(-1, 0, 0), (0, 1, 1), (1, 0, 2), (0, -1, 3)]
    
    for _ in range(longueur_min):
        # Shuffle permet de mélanger les éléments d'une liste. On mélange les directions
        random.shuffle(directions)
        for dl, dc, d in directions:
            nl, nc = lig + dl, col + dc
            # Vérifie que la case (nl, nc) est valide
            if 0 <= nl < len(donjon) and 0 <= nc < len(donjon[0]):
                # Ouvrir les murs entre la case actuelle et la suivante
                salle = list(donjon[lig][col])
                salle[d] = True
                donjon[lig][col] = tuple(salle)

                # Ouvrir le mur entre la case suivante et la case actuelle
                opp = (d + 2) % 4
                salle_voisine = list(donjon[nl][nc])
                salle_voisine[opp] = True
                donjon[nl][nc] = tuple(salle_voisine)

                # MAJ de la position
                lig, col = nl, nc
                chemin.append((lig, col))
                visites.add((lig, col))
                break
    return chemin


def remplir_aleatoirement(donjon, proba=0.4):
    for l in range(len(donjon)):
        for c in range(len(donjon[0])):
            salle = list(donjon[l][c])
            for i in range(4):
                # random() = Nombre aléatoire entre 0 et 1
                if random.random() < proba:
                    salle[i] = True
            donjon[l][c] = tuple(salle)


def generer_niveau(lignes, colonnes):
    donjon = creer_donjon_vide(lignes, colonnes)
    
    # Placement aléatoire de l'aventurier
    toutes_positions = [(l, c) for l in range(lignes) for c in range(colonnes)]
    # Choice prend un élément aléatoire d'une liste
    start_pos = random.choice(toutes_positions)
    aventurier = [start_pos, 1] # Position et niveau initial
    
    # On creuse le chemin et on ouvre les salles fermées
    creuser_chemin(donjon, start_pos, longueur_min=(lignes * colonnes) // 3)
    garantir_ouvertures(donjon)
    
    # Nombre aléatoire de dragons
    nb_dragons = random.randint(2, lignes-1)
    
    # On prépare les positions possibles (toutes sauf celle de l'aventurier)
    possibilites = [p for p in toutes_positions if p != start_pos]
    random.shuffle(possibilites)
    
    dragons = []
    for i in range(nb_dragons):
        pos_dragon = possibilites[i]
        # On peut aussi rendre le niveau du dragon aléatoire (ex: entre 1 et 3)
        niveau_dragon = i + 1
        dragons.append([pos_dragon, niveau_dragon])
    
    return donjon, aventurier, dragons, []


def garantir_ouvertures(donjon):
    """S'assure que chaque case a entre 1 et 4 ouvertures aléatoires."""
    for l in range(len(donjon)):
        for c in range(len(donjon[0])):
            salle = list(donjon[l][c])
            
            # Si la case est totalement fermée (4 murs)
            if not any(salle):
                # On choisit un nombre aléatoire de portes à ouvrir (1 à 4)
                nb_portes = random.randint(1, 4)
                # On choisit des indices de directions (0=H, 1=D, 2=B, 3=G) sans répétition
                directions = random.sample([0, 1, 2, 3], nb_portes)
                
                for d in directions:
                    salle[d] = True
            
            donjon[l][c] = tuple(salle)





#==========================================================
#                   DONNÉES DU DONJON
#==========================================================

three = ["╦","╣","╩","╠"]
two_opps = ["╝","╗","╔","╚"]
two_line = ["═", "║"]
one = ["╨","╞","╥","╡"]

NB_L = 5
NB_C = 5


#donjon d'essai petit
"""donjon = [
   [(False, True, True, False), (False, False, True, False)],
   [(True, True, False, True), (True, True, True, False)]
]"""
#donjon d'essai grand
"""DONJON_INIT = [
    [(False, True,  True,  True),  (False, True,  False, True),  (False, True,  False, True),  (False, True,  False, True),  (False, True,  True,  True)],
    [(True,  False, True,  True),  (False, False, True,  False), (False, False, True,  False), (False, False, True,  False), (True,  False, True,  False)],
    [(True,  False, True,  True),  (True,  True,  True,  False), (True,  True,  True,  True),  (False, True,  True,  True),  (True,  False, True,  False)],
    [(True,  False, False, True),  (False, True, False, False), (False, True, False, False), (False, True, False, False), (True,  False, False, False)],
    [(True,  True,  False, True),  (False, True,  False, True),  (True,  True,  False, True),  (False, True,  False, True),  (True,  True,  False, True)]
]"""

# initialise le donjon avec le contenu du fichier donjon.txt
#DONJON_INIT, AVENTURIER_INIT, DRAGONS_INIT, PIECES_INIT = charger_donjon("donjon.txt")
DONJON_INIT, AVENTURIER_INIT, DRAGONS_INIT, PIECES_INIT = generer_niveau(NB_L, NB_C)

donjon = [list(row) for row in DONJON_INIT]
AVENTURIER = list(AVENTURIER_INIT)
DRAGONS = [list(d) for d in DRAGONS_INIT]
PIECES = list(PIECES_INIT)





# 2. INITIALISATION D'UNE PARTIE
# On utilise les valeurs d'initialisation pour créer une NOUVELLE partie
donjon = [list(row) for row in DONJON_INIT]
AVENTURIER = list(AVENTURIER_INIT)
DRAGONS = [list(d) for d in DRAGONS_INIT]
PIECES = list(PIECES_INIT)



#cases et zones de clics
TILE = 150
OFFSET = 50

LARGEUR = 800
HAUTEUR = 800

# Variable d'état pour le jeu
EST_TOUR_DONJON = True

cree_fenetre(LARGEUR, HAUTEUR)

nb_lignes = len(donjon)
nb_colonnes = len(donjon[0])
TILE = min(800 // nb_lignes, 800 // nb_colonnes) # Ajuste la taille selon la fenêtre


OFFSET_X = (LARGEUR - TILE * nb_colonnes) // 2
OFFSET_Y = (HAUTEUR - TILE * nb_lignes) // 2




MESSAGE_FIN = "" # Chaîne vide pour indiquer que le jeu est en cours


#==========================================================
#                   LOGIQUE DU DONJON
#==========================================================

def tour_joueur(donjon):
    """
    Fonction principale qui gère l'action du joueur (clic sur une salle).
    Elle fait tourner la salle à la position donnée.
    """
    global MESSAGE_FIN
    
    if intention is None or len(intention) <= 1:
        return False

    # L'aventurier se déplace le long du chemin
    for i in range(1, len(intention)):
        lig, col = intention[i]
        
        # 1. Mise à jour de la position de l'aventurier
        AVENTURIER[0] = (lig, col)
        
        if (lig, col) in PIECES:
            PIECES.remove((lig, col)) # Collecte la piece
            print("Piece collectée!")
            return False, MESSAGE_FIN # Fin du tour après collection
        
        
        # 2. Vérification de la présence d'un dragon
        dragon_trouve = -1
        for j, (d_pos, d_niv) in enumerate(DRAGONS):
            if d_pos == (lig, col):
                dragon_trouve = j
                break

        if dragon_trouve != -1:
            d_niv = DRAGONS[dragon_trouve][1]
            aventurier_niv = AVENTURIER[1]
            
            # Combat!
            if aventurier_niv >= d_niv:
                #remplacer par une écran
                print(f"Victoire! L'aventurier (niv {aventurier_niv}) tue le dragon (niv {d_niv}).")
                AVENTURIER[1] += 1
                DRAGONS.pop(dragon_trouve)
                
                if not DRAGONS:
                    MESSAGE_FIN = "VICTOIRE ! Tous les dragons sont vaincus !"
                    return True, MESSAGE_FIN # Partie gagnée
                
                return False, MESSAGE_FIN # Fin du tour après combat
            
            else:
                MESSAGE_FIN = f"DÉFAITE ! Le dragon de niveau {d_niv} a tué l'aventurier de niveau {aventurier_niv}."
                return True, MESSAGE_FIN # Partie perdue

    return False, MESSAGE_FIN

def tourner_salle(salle):
    """
    Prend un tuple (Haut, Droite, Bas, Gauche) et le fait tourner de 90°
    dans le sens des aiguilles d'une montre.
    """
    haut, droite, bas, gauche = salle
    # Le nouveau Haut devient ce qui était à Gauche, etc.
    return (gauche, haut, droite, bas)

def sont_connectees(salle_A, salle_B, direction):
    """
    Renvoie True si on peut passer de la salle A vers la salle B dans la direction donnée.
    Direction : 0 (Haut), 1 (Droite), 2 (Bas), 3 (Gauche)
    """
    # 1. Est-ce que la salle A est ouverte dans cette direction ?
    if not salle_A[direction]:
        return False # C'est un mur, on ne peut pas sortir
    
    # 2. Quelle est la direction opposée ? (Pour entrer dans B)
    # Si je vais en haut (0), j'arrive par le bas (2) de B.
    # Si je vais à droite (1), j'arrive par la gauche (3) de B.
    # Astuce mathématique : (d + 2) modulo 4 donne l'opposé.
    direction_opposee = (direction + 2) % 4
    
    # 3. Est-ce que la salle B est ouverte en face ?
    if not salle_B[direction_opposee]:
        return False # C'est un mur en face, on ne peut pas entrer
        
    return True


def cases_accessibles(donjon, lig, col):
    """
    Renvoie la liste des coordonnées [(l, c), ...] des cases où on peut aller
    depuis la position (lig, col).
    """
    possibles = []
    
    # Les 4 directions : 0:Haut, 1:Droite, 2:Bas, 3:Gauche
    # Les décalages (ligne, colonne) correspondants :
    # Haut = ligne - 1
    # Droite = colonne + 1
    # Bas = ligne + 1
    # Gauche = colonne - 1
    deltas = [(-1, 0), (0, 1), (1, 0), (0, -1)]

    for direction in range(4):
        delta_l, delta_c = deltas[direction]
        voisin_lig = lig + delta_l
        voisin_col = col + delta_c

        # 1. On vérifie qu'on ne sort pas du tableau (limites du donjon)
        if 0 <= voisin_lig < len(donjon) and 0 <= voisin_col < len(donjon[0]):
            
            salle_actuelle = donjon[lig][col]
            salle_voisine = donjon[voisin_lig][voisin_col]
            
            # 2. On utilise TA fonction pour voir si le passage est ouvert
            if sont_connectees(salle_actuelle, salle_voisine, direction):
                possibles.append((voisin_lig, voisin_col))
    
    return possibles



# ==========================================================
#                  DEPLACEMENT DES DRAGONS
# ==========================================================

def deplacer_dragons(donjon):
    
    """
    S'occupe du dépacement des dragons après le tour de l'aventurier et s'occupe des combats nécessaires
    """
    
    global DRAGONS, AVENTURIER, MESSAGE_FIN
     
    nouvelle_liste = []
     
    for (pos, niv) in DRAGONS:

        lig, col = pos
        
        accessibles = cases_accessibles(donjon, lig, col)

        
        if accessibles:
            # Choix aléatoire parmi les cases accessibles avec choice
            # choice() choisi un element aléatoire d'une séquence
            new_pos = random.choice(accessibles)
        else:
            # Si aucune sortie possible on ne bouge pas
            new_pos = pos
            
        # Vérifier si le dragon rencontre l'aventurier
        if new_pos == AVENTURIER[0]:
            
            # Combat !
            if niv > AVENTURIER[1]:
                MESSAGE_FIN = f"DÉFAITE ! Le dragon de niveau {niv} a tué l'aventurier."
                return True #game over
            else:
                # L'aventurier gagne et monte de niveau
                AVENTURIER[1] += 1
                print("Un dragon attaquant a été vaincu par l'aventurier !")
                continue  # ne pas remettre ce dragon dans la liste (il est mort)
        
        
        nouvelle_liste.append([new_pos, niv])
        
    DRAGONS = nouvelle_liste
    return False  # pas game over



# ==========================================================
#                   RECHERCHE DE CHEMIN
# ==========================================================

def trouver_chemin(donjon, start_pos, end_pos):
    """
    Trouve le chemin le plus court de start_pos à end_pos,
    en simulant la file d'attente avec une liste (sans deque).
    """
    if start_pos == end_pos:
        return [start_pos]

    # On utilise une liste standard au lieu de deque
    queue = [(start_pos, [start_pos])]
    
    # Ensemble pour garder trace des positions visitées
    visited = {start_pos}

    while queue:
        (current_pos, current_path) = queue.pop(0)  # Défiler le premier élément

        # Trouver les voisins accessibles
        lig, col = current_pos
        neighbors = cases_accessibles(donjon, lig, col)

        for neighbor in neighbors:
            if neighbor not in visited:
                if neighbor == end_pos:
                    # Chemin trouvé !
                    return current_path + [neighbor]

                # Marquer comme visité et mettre en file d'attente
                visited.add(neighbor)
                new_path = current_path + [neighbor]
                queue.append((neighbor, new_path))
    
    return [] # Aucun chemin trouvé



# ==========================================================
#                    AJOUTER DES PIECES
# ==========================================================

def ajoute_piece(pos):
    """
    Ajoute une piece à la position donnée (lig, col) si elle n'y est pas déjà.
    """
    global PIECES, DRAGONS
    lig, col = pos
    
    if pos not in PIECES and pos not in [d_pos for d_pos, d_niv in DRAGONS] and pos not in [a_pos for a_pos in AVENTURIER]:
        PIECES.append(pos) # L'ajoute à la liste globale
        print(f"piece ajoutée en {pos}")
    else:
        print(f"Il y a déjà un élément en {pos}!")
    

# ==========================================================
#             CALCUL D'INTENTION AUTOMATIQUE
# ==========================================================

def intention_automatique(donjon, position_aventurier, dragons, pieces_positions):
    """
    Calcule le chemin le plus court vers la piece la plus proche,
    SINON calcule le chemin vers le dragon accessible de plus haut niveau.
    """
    
    meilleure_intention = None
    
    chemin_piece_le_plus_court = None
    longueur_min = float('inf')

    # Parcourir toutes les pieces
    for s_pos in pieces_positions:
        chemin = trouver_chemin(donjon, position_aventurier, s_pos)
        
        if chemin and len(chemin) < longueur_min:
            longueur_min = len(chemin)
            chemin_piece_le_plus_court = chemin

    # Si un chemin vers une piece est trouvé, C'EST LA MEILLEURE INTENTION.
    if chemin_piece_le_plus_court:
        return chemin_piece_le_plus_court

    
    # --- PRIORITY 2: CHERCHER LE DRAGON LE PLUS FORT (Seulement si aucune piece n'est accessible) ---
    niveau_max_accessible = -1

    for d_pos, d_niv in dragons:
        chemin = trouver_chemin(donjon, position_aventurier, d_pos)

        if chemin and d_niv > niveau_max_accessible:
            niveau_max_accessible = d_niv
            meilleure_intention = chemin

    return meilleure_intention # Sera le chemin vers le dragon le plus fort, ou None



#========================================
#              AFFICHAGE MENU
#========================================

def affiche_menu():
    efface_tout()

    bouton_x1 = 300
    bouton_y1 = 375
    bouton_x2 = 500
    bouton_y2 = 450

    # Bouton Start
    rectangle(bouton_x1, bouton_y1, bouton_x2, bouton_y2,
              couleur="lime", remplissage="green")

    #Bouton EDITEUR
    ed_x1, ed_y1 = 280, 500
    ed_x2, ed_y2 = 520, 575
    rectangle(ed_x1, ed_y1, ed_x2, ed_y2, couleur="orange", remplissage="yellow")
    texte((ed_x1+ed_x2)//2, (ed_y1+ed_y2)//2 + 5, "EDITEUR", police="courier new", taille=40, couleur="red", ancrage='center')


    # Titre (double contour)
    texte(410, 100, "WALL IS YOU",
          police="courier new", taille=51,
          couleur="black", ancrage='center')

    texte(410, 100, "WALL IS YOU",
          police="courier new", taille=50,
          couleur="yellow", ancrage='center')

    # Texte du bouton
    texte((bouton_x1+bouton_x2)//2,
          (bouton_y1+bouton_y2)//2 + 5,
          "start",
          police="courier new", taille=50,
          couleur="blue", ancrage='center')

    mise_a_jour()

    return (bouton_x1, bouton_y1, bouton_x2, bouton_y2), (ed_x1, ed_y1, ed_x2, ed_y2)




#==========================================================
#             CONVERSION DES SALLES EN ASCII
#==========================================================

def get_char(cell):
    # Compter les ouvertures
    openings = 0
    for i in range(4):
        #si le côté est True on rajoute un ouverture
        if cell[i]:
            openings += 1
    # pas d'orientation
    if openings == 4:
        return '╬'

    #prend l'orientation du False
    if openings == 3:
        for z in range(4):
            if not cell[z]:
                return three[z]
    
    # il y les coins et les lignes
    if openings == 2:
        opened = []
        closed = []
        for i in range(4):
            if cell[i]:
                opened.append(i)
            else:
                closed.append(i)
        # soit N-S donc |0-2|=2 ou E-O donc |1-3|=2 sinon c'est un coins
        if abs(opened[0] - opened[1]) == 2:
            if opened[0] == 0 or opened[1] == 0:
                return "║"
            else:
                return "═"
        #On cherche les côtés fermés
        if closed[0] == 1 and closed[1] == 2: return "╝"
        if closed[0] == 0 and closed[1] == 1: return "╗"
        if closed[0] == 0 and closed[1] == 3: return "╔"
        return "╚"
    
    # Prend le côté ouvert
    if openings == 1:
        for z in range(4):
            if cell[z]:
                return one[z]
    #si aucune
    return " "


#==========================================================
#                INTENTION DE L'AVENTURIER
#==========================================================

intention = [] #liste des position

def dessine_intention(chemin):
    # S'il n'y a pas de chemin ou qu'il est trop court (juste la position de départ)
    if chemin is None or len(chemin) < 2:
        return
    
    # On parcourt le chemin à partir de la 2ème case (indice 1)
    # On ne dessine pas sur la case 0 car c'est là où est l'aventurier
    for i in range(1, len(chemin)):
        (lig, col) = chemin[i]

        # Calcul du centre de la case cible
        X = OFFSET_X + col * TILE
        Y = OFFSET_Y + lig * TILE
        center_x = X + TILE // 2
        center_y = Y + TILE // 2

        # On pose notre marqueur magique
        # On le fait un peu plus petit que la case (ex: 64x64 ou 80x80)
        # Assure-toi d'avoir créé l'image 'path_marker.png' !
        image(center_x, center_y, 'path_marker.png', 
              largeur=80, hauteur=80, ancrage='center')


#==========================================================
#                    AFFICHAGE FLTK
#==========================================================

def dessine_salle(cell, X, Y):
    # L'épaisseur s'adapte à la taille de la case (ex: 15% de TILE)
    epaisseur = max(2, TILE // 8) 
    marge = 0

    haut, droite, bas, gauche = cell

    # Mur HAUT
    if not haut:
        rectangle(X, Y, X + TILE, Y + epaisseur, remplissage="black")

    # Mur DROIT
    if not droite:
        rectangle(X + TILE - epaisseur, Y, X + TILE, Y + TILE, remplissage="black")

    # Mur BAS
    if not bas:
        rectangle(X, Y + TILE - epaisseur, X + TILE, Y + TILE, remplissage="black")

    # Mur GAUCHE
    if not gauche:
        rectangle(X, Y, X + epaisseur, Y + TILE, remplissage="black")


def dessine_donjon():
    efface_tout()
    
    # --- NOUVEAU : LE GRAND FOND (Background) ---
    # On calcule la taille totale de la zone de jeu
    largeur_donjon = nb_colonnes * TILE
    hauteur_donjon = nb_lignes * TILE
    
    # On trouve le centre pour placer l'image
    x_centre = OFFSET_X + largeur_donjon // 2
    y_centre = OFFSET_Y + hauteur_donjon // 2
    
    # On dessine l'image background.png UNE SEULE FOIS en grand derrière tout
    image(x_centre, y_centre, 'map.png', 
          largeur=largeur_donjon, hauteur=hauteur_donjon, ancrage='center')
    
    # --- SUITE CLASSIQUE (Murs, Persos...) ---
    for lig in range(nb_lignes):
        for col in range(nb_colonnes):

            X = OFFSET_X + col*TILE
            Y = OFFSET_Y + lig*TILE

            # J'ai SUPPRIMÉ la ligne qui dessinait 'floor.png' ici.
            # On ne garde que le cadre noir pour voir les cases.
            rectangle(X, Y, X+TILE, Y+TILE, couleur="black", epaisseur=1)


#             c = get_char(donjon[lig][col])
#             
#             # Les murs (signes ascii rouges)
#             texte(X + TILE//2, Y + TILE//2,
#                   c, police="courier new", taille=TILE//2, couleur="red", ancrage='center')

            # Dessin du sol
            image(
                X + TILE // 2,
                Y + TILE // 2,
                'floor.png',
                largeur=TILE,
                hauteur=TILE,
                ancrage='center'
            )

            # Dessin des murs
            dessine_salle(donjon[lig][col], X, Y)

            # Afficher l'Aventurier
            if AVENTURIER and lig == AVENTURIER[0][0] and col == AVENTURIER[0][1]:
                image(X + TILE//2, Y + TILE//2, 'knight.png', largeur=TILE//2, hauteur=TILE//2, ancrage='center', tag='im')
                texte(X + TILE//2+30, Y + TILE//2-30, str(AVENTURIER[1]), taille=30, couleur="white", ancrage='center')
                
            # Afficher les Dragons
            for pos, niveau in DRAGONS:
                if lig == pos[0] and col == pos[1]:
                    image(X + TILE//2, Y + TILE//2, 'ghost.png', largeur=TILE//2, hauteur=TILE//2, ancrage='center', tag='im')
                    texte(X + TILE//2+30, Y + TILE//2-30, str(niveau), taille=20, couleur="red", ancrage='center')
            
            # Afficher les pieces
            if (lig, col) in PIECES:
                image(X + TILE//2, Y + TILE//2, 'coin.png', largeur=TILE//2, hauteur=TILE//2, ancrage='center', tag='im')

    # Dessiner l'intention (le chemin rouge)
    dessine_intention(intention)
    
    # Afficher message fin si besoin
    affiche_message_fin()
            
    # Mise à jour de l'écran
    mise_a_jour()



#==========================================================
#             AFFICHAGE FIN DE PARTIE
#==========================================================

def affiche_message_fin():
    if not MESSAGE_FIN:
        return # Rien à afficher si le jeu n'est pas fini
    
    # Paramètres d'affichage
    x_centre, y_centre = LARGEUR // 2, HAUTEUR // 2
    
    # Fond du message
    rectangle(50, 100, 750, 400, couleur="black", remplissage="grey")
    
    if "VICTOIRE" in MESSAGE_FIN:
        # Message Victoire
        texte(x_centre, 170, "VICTOIRE !", police="courier new", taille=50, couleur="yellow", ancrage='center')
    else:
        # Message Défaite (GAME OVER)
        texte(x_centre, 170, "GAME OVER", police="courier new", taille=51, couleur="black", ancrage='center')
        texte(x_centre, 170, "GAME OVER", police="courier new", taille=50, couleur="red", ancrage='center')

    # Instructions
    texte(x_centre, 250, "Appuyer sur R pour recommencer", police="courier new", taille=25, couleur="black", ancrage='center')
    texte(x_centre, 300, "Ou sur echap pour revenir au menu", police="courier new", taille=25, couleur="black", ancrage='center')
    
    mise_a_jour() # Force l'affichage immédiatement après le dessin



#==========================================================
#                         MUR
#==========================================================

def basculer_mur_editeur(donjon, lig, col, direction):
    """
    Ouvre ou ferme un mur UNIQUEMENT sur la case cliquée
    Direction : 0=Haut, 1=Droite, 2=Bas, 3=Gauche
    """
    salle = list(donjon[lig][col])
    salle[direction] = not salle[direction]
    donjon[lig][col] = tuple(salle)

def creer_donjon_true(lignes, colonnes):
    return [[(True, True, True, True) for _ in range(colonnes)] for _ in range(lignes)]





#==========================================================
#                   BOUCLE PRINCIPALE (Jeu complet)
#==========================================================

while True: # --- BOUCLE 1 : Le cycle complet du jeu (Menu -> Jeu -> Menu) ---
    
    # 1. AFFICHER LE MENU
    (bx1, by1, bx2, by2), (ex1, ey1, ex2, ey2) = affiche_menu()
    
    # Attendre le clic sur START
    start_game = False
    edit = False
    en_editeur = False
    while True:
        ev = attend_ev() 
        tev = type_ev(ev)

        if tev == "Quitte":
            ferme_fenetre()
            exit()

        if tev == "ClicGauche":
            x = abscisse(ev)
            y = ordonnee(ev)
            if bx1 <= x <= bx2 and by1 <= y <= by2:
                start_game = True
                break # On sort du menu pour aller au jeu
            elif ex1 <= x <= ex2 and ey1 <= y <= ey2:
                edit = True
                break

    # lorsque l'on clique sur le bouton start dans le menu ou après le bouton échap, on refais un donjon
    if start_game:    
        DONJON_INIT, AVENTURIER_INIT, DRAGONS_INIT, PIECES_INIT = generer_niveau(NB_L, NB_C)
        
        # MISE À JOUR DES PARAMÈTRES DE TAILLE
        nb_lignes = len(DONJON_INIT)
        nb_colonnes = len(DONJON_INIT[0])
        TILE = 700 // max(nb_lignes, nb_colonnes)
        OFFSET_X = (LARGEUR - TILE * nb_colonnes) // 2
        OFFSET_Y = (HAUTEUR - TILE * nb_lignes) // 2
        
        #INITIALISATION DE LA PARTIE COURANTE
        donjon = [list(row) for row in DONJON_INIT]
        AVENTURIER = list(AVENTURIER_INIT)
        DRAGONS = [list(d) for d in DRAGONS_INIT]
        PIECES = list(PIECES_INIT)
        
        MESSAGE_FIN = ""
        EST_TOUR_DONJON = True
        
        # Calcul initial
        if AVENTURIER:
            intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
        else:
            intention = []

        dessine_donjon()

        # 3. BOUCLE DE JEU (La partie en cours)
        en_jeu = True
        while en_jeu:
            ev = attend_ev()
            tev = type_ev(ev)

            if tev == "Quitte":
                ferme_fenetre()
                exit()

            # --- GESTION DES TOUCHES CLAVIER ---
            if tev == "Touche":
                nom_touche = touche(ev) # Renvoie le nom de la touche (ex: 'space', 'r', 'Escape')

                # TOUCHE ECHAP : Retour au menu
                if nom_touche == 'Escape':
                    en_jeu = False # On casse la boucle de jeu, on remonte au Menu
                    # relance également le jeu de zéro

                # TOUCHE R : Reset de la partie
                elif nom_touche == 'r':
                    print("Reset de la partie !")
                    # On remet tout comme au début
                    # Remplacement pour l'initialisation et le reset de la partie :
                    donjon = [list(row) for row in DONJON_INIT]
                    AVENTURIER = list(AVENTURIER_INIT)
                    DRAGONS = [list(dragon) for dragon in DRAGONS_INIT]
                    PIECES = list(PIECES_INIT)

                    # etc.
                    MESSAGE_FIN = ""
                    EST_TOUR_DONJON = True
                    if AVENTURIER:
                        intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
                    else:
                        intention = []

                    dessine_donjon()
                
                # TOUCHE S : Sauvegarde dans le fichier save.txt
                elif nom_touche == 's':
                    sauvegarder_partie("save.txt")
                    print("Partie sauvegardée.")

                # TOUCHE L : Chargement dans le fichier save.txt
                elif nom_touche == 'l':
                    charger_partie("save.txt")
                    if AVENTURIER:
                        intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
                    else:
                        intention = []

                    dessine_donjon()
                    print("Partie chargée.")
                    
                # TOUCHE C : Chargement dans le fichier custom_level.txt
                elif nom_touche == 'c':
                    charger_partie("custom_level.txt")
                    if AVENTURIER:
                        intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
                    else:
                        intention = []

                    dessine_donjon()
                    print("Partie chargée.")
                
                # TOUCHE ESPACE : Jouer le tour
                elif nom_touche == 'space' and not MESSAGE_FIN:
                    if EST_TOUR_DONJON:
                        if intention and len(intention) > 1:
                            game_over, MESSAGE_FIN = tour_joueur(donjon)
                            
                            #déplacement des dragons
                            if not game_over:
                                game_over_dragons = deplacer_dragons(donjon)
                                if game_over_dragons:
                                    print("Fin de partie : attaqué par un dragon.")
                                    EST_TOUR_DONJON = False
                                    dessine_donjon()
                                    continue
                            
                            
                            
                            
                            
                            #fait le mouvement de l'aventurier MAIS l'intention reste jusqu'à ce qu'on appuie sur espace
                            intention = [] 
                            if AVENTURIER:
                                intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
                            else:
                                intention = []

                            EST_TOUR_DONJON = True
                            dessine_donjon()
                            
                            if game_over:
                                print("Fin de partie.")
                                print(MESSAGE_FIN)
                                EST_TOUR_DONJON = False
                                dessine_donjon()
                                # On reste là pour afficher le message, le joueur fera Echap ou R
                                
                            
                            else:
                                print("Bloqué.")
                                dessine_donjon()
                    else:
                        # C'était le tour de l'aventurier, on repasse au donjon
                        intention = [] 
                        EST_TOUR_DONJON = True
                        if AVENTURIER:
                            intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
                        else:
                            intention = []

                        print("Au tour du Donjon.")
                        dessine_donjon()

            # --- GESTION DES CLICS (Rotation) ---
            if tev == "ClicGauche":
                x = abscisse(ev)
                y = ordonnee(ev)

                col = (x - OFFSET_X) // TILE
                lig = (y - OFFSET_Y) // TILE

                if 0 <= lig < nb_lignes and 0 <= col < nb_colonnes:
                    if EST_TOUR_DONJON and not MESSAGE_FIN:
                        # Tourner la salle
                        donjon[lig][col] = tourner_salle(donjon[lig][col])
                        # Recalculer l'intention
                        if AVENTURIER:
                            intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
                        else:
                            intention = []

                        dessine_donjon()
            elif tev == "ClicDroit":
                x = abscisse(ev)
                y = ordonnee(ev)

                col = (x - OFFSET_X) // TILE
                lig = (y - OFFSET_Y) // TILE

                if 0 <= lig < nb_lignes and 0 <= col < nb_colonnes:
                    if EST_TOUR_DONJON and not MESSAGE_FIN:
                        # rajouter une piece
                        ajoute_piece((lig, col))
                        # Recalculer l'intention
                        if AVENTURIER:
                            intention = intention_automatique(donjon, AVENTURIER[0], DRAGONS, PIECES)
                        else:
                            intention = []

                        dessine_donjon()
    
    
    
    
    elif edit == True:
        en_editeur = True
        # --- INITIALISATION DU DONJON VIDE POUR L'ÉDITEUR ---
        nb_lignes = NB_L
        nb_colonnes = NB_C

        donjon = creer_donjon_true(nb_lignes, nb_colonnes)
        AVENTURIER = []
        DRAGONS = []
        PIECES = []

        TILE = 700 // max(nb_lignes, nb_colonnes)
        OFFSET_X = (LARGEUR - TILE * nb_colonnes) // 2
        OFFSET_Y = (HAUTEUR - TILE * nb_lignes) // 2

        intention = []

    while en_editeur:
        efface_tout()
        dessine_donjon()
        
        ev = attend_ev()
        tev = type_ev(ev)
        if tev == "Quitte":
            ferme_fenetre()
            exit()

        if tev == "Touche":
            nom = touche(ev)
            if nom == 'Escape':
                en_editeur = False
                break
            
            elif nom == 's':
                # On demande le nom du fichier dans la console pour faire simple
                print("Sauvegarde du niveau...")
                # On s'assure qu'il y a un aventurier
                if len(AVENTURIER) == 0:
                    print("Erreur : Placez un aventurier avant de sauvegarder !")
                else:
                    sauvegarder_partie("custom_level.txt")
                    print("Niveau sauvegardé dans 'custom_level.txt' !")

        if tev == "ClicGauche":
            x, y = abscisse(ev), ordonnee(ev)
            col = (x - OFFSET_X) // TILE
            lig = (y - OFFSET_Y) // TILE

            if 0 <= lig < nb_lignes and 0 <= col < nb_colonnes:
                # Analyse précise : où a-t-on cliqué DANS la case ?
                local_x = (x - OFFSET_X) % TILE
                local_y = (y - OFFSET_Y) % TILE
                
                # Marge pour considérer qu'on clique sur un mur (ex: 20%)
                marge = TILE * 0.25 
                
                # LOGIQUE DES MURS (Clic sur les bords)
                if local_y < marge: basculer_mur_editeur(donjon, lig, col, 0)
                elif local_x > TILE - marge: basculer_mur_editeur(donjon, lig, col, 1)
                elif local_y > TILE - marge: basculer_mur_editeur(donjon, lig, col, 2)
                elif local_x < marge: basculer_mur_editeur(donjon, lig, col, 3)

                
                # LOGIQUE DES ENTITÉS (Clic au centre)
                else:
                    # On cycle : Rien -> Aventurier -> Dragon -> Pièce -> Rien
                    
                    # 1. Vérifier ce qu'il y a déjà
                    is_aventurier = (len(AVENTURIER) > 0 and AVENTURIER[0] == (lig, col))
                    is_dragon = False
                    index_dragon = -1
                    for i, (d_pos, d_niv) in enumerate(DRAGONS):
                        if d_pos == (lig, col):
                            is_dragon = True
                            index_dragon = i
                    is_piece = (lig, col) in PIECES
                    
                    # 2. Appliquer le cycle
                    if not is_aventurier and not is_dragon and not is_piece:
                        # Mettre Aventurier (On enlève l'ancien s'il existe)
                        AVENTURIER = [(lig, col), 1] 
                    
                    elif is_aventurier:
                        # Enlever Aventurier -> Mettre Dragon
                        AVENTURIER = []
                        niveau_dragon = len(DRAGONS) + 1
                        DRAGONS.append([(lig, col), niveau_dragon]) # Dragon niveau 1 par défaut
                    
                    elif is_dragon:
                        # Enlever Dragon -> Mettre Pièce
                        DRAGONS.pop(index_dragon)
                        PIECES.append((lig, col))
                        
                    elif is_piece:
                        # Enlever Pièce -> Rien
                        PIECES.remove((lig, col))

                    dessine_donjon()
                    
                    mise_a_jour()
    
ferme_fenetre()



    

