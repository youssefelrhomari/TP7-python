import json
from datetime import datetime
from abc import ABC, abstractmethod

# --- Définition des Mixins ---

class Horodatable(ABC):
    """Mixin ajoutant la capacité de logger une action avec l'heure."""
    def horodatage(self, message="Action"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[LOG] {message} effectuée à {timestamp}")
        return timestamp

class Validable(ABC):
    """Mixin permettant de valider l'intégrité des données."""
    def valider(self):
        # On vérifie si l'attribut 'titre' existe et n'est pas vide
        if not getattr(self, "titre", None):
            raise ValueError("Erreur de validation : Le titre est manquant.")
        print("Validation : Données valides.")

class Serializable(ABC):
    """Mixin permettant de convertir l'objet en JSON."""
    def to_json(self):
        # On récupère le dictionnaire de l'objet (__dict__)
        # On exclut les attributs privés (commençant par _) si nécessaire
        data = {k: v for k, v in self.__dict__.items() if not k.startswith('_')}
        return json.dumps(data, ensure_ascii=False, indent=4)

class Historisable(ABC):
    """Mixin gérant un historique des actions."""
    def __init__(self):
        # Initialisation de la liste si elle n'existe pas encore
        if not hasattr(self, '_historique'):
            self._historique = []

    def ajouter_historique(self, action):
        # S'assurer que la liste existe (cas où __init__ n'est pas appelé par le parent)
        if not hasattr(self, '_historique'):
            self._historique = []
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._historique.append(f"{timestamp} - {action}")

    def afficher_historique(self):
        print(f"--- Historique de '{getattr(self, 'titre', 'Document')}' ---")
        if hasattr(self, '_historique') and self._historique:
            for entree in self._historique:
                print(entree)
        else:
            print("Aucun historique disponible.")
        print("-----------------------------------")

# --- Classe Principale ---

class Document(Horodatable, Validable, Serializable, Historisable):
    def __init__(self, titre, contenu):
        # Initialisation explicite pour les mixins qui ont un état (Historisable)
        Historisable.__init__(self) 
        self.titre = titre
        self.contenu = contenu

    def sauvegarder(self):
        print(f"\nTraitement du document : '{self.titre}'...")
        
        # 1. Validation
        self.valider()
        
        # 2. Horodatage
        self.horodatage("Sauvegarde")
        
        # 3. Ajout à l'historique
        self.ajouter_historique("Sauvegarde effectuée")
        
        print("Document sauvegardé avec succès.")

    def modifier_contenu(self, nouveau_contenu):
        self.contenu = nouveau_contenu
        self.horodatage("Modification")
        self.ajouter_historique("Contenu modifié")

# --- Exemple d'utilisation ---

try:
    # Création du document
    doc = Document("Rapport Annuel", "Ceci est le contenu initial.")

    # Action 1 : Sauvegarde
    doc.sauvegarder()

    # Action 2 : Modification
    doc.modifier_contenu("Contenu mis à jour pour la version finale.")

    # Action 3 : Export JSON (Serializable)
    print("\n--- Export JSON ---")
    json_output = doc.to_json()
    print(json_output)

    # Action 4 : Affichage de l'historique (Historisable)
    print("\n")
    doc.afficher_historique()

except ValueError as e:
    print(f"Erreur : {e}")