import copy
from datetime import datetime

# --- 1. Définition des Mixins ---

class ValidationMixin:
    """Mixin responsable de la validation des données."""
    def valider_titre(self, titre):
        if not titre or not isinstance(titre, str) or not titre.strip():
            raise ValueError("Le titre est obligatoire et ne peut pas être vide.")

class HistoriqueMixin:
    """Mixin responsable de la conservation des états précédents."""
    def __init__(self):
        # Initialisation de la liste d'historique si elle n'existe pas
        if not hasattr(self, 'historique'):
            self.historique = []

    def sauvegarder_etat(self, contenu_actuel):
        # On utilise copy pour s'assurer de stocker une valeur figée (utile si c'était un objet mutable)
        valeur_figee = copy.copy(contenu_actuel)
        entree = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "contenu": valeur_figee
        }
        self.historique.append(entree)

    def afficher_versions_precedentes(self):
        print(f"--- Historique des modifications ---")
        if not self.historique:
            print("Aucune modification enregistrée.")
        for item in self.historique:
            print(f"[{item['date']}] Ancienne valeur : {item['contenu']}")

class JournalisationMixin:
    """Mixin responsable de l'affichage des logs dans la console."""
    def journaliser(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[JOURNAL {timestamp}] {message}")

# --- 2. Classe Principale Tâche ---

class Tache(ValidationMixin, HistoriqueMixin, JournalisationMixin):
    def __init__(self, titre, description):
        # 1. Validation (via ValidationMixin)
        self.valider_titre(titre)
        
        # 2. Initialisation explicite de l'état du mixin Historique
        HistoriqueMixin.__init__(self)
        
        # 3. Affectation des attributs
        self.titre = titre
        self.description = description
        self.date_creation = datetime.now()
        
        # 4. Journalisation (via JournalisationMixin)
        self.journaliser(f"Création de la tâche : '{self.titre}'")

    def mettre_a_jour(self, nouvelle_description):
        # Sauvegarde de l'ancienne description avant modification (via HistoriqueMixin)
        self.sauvegarder_etat(self.description)
        
        # Mise à jour
        self.description = nouvelle_description
        
        # Journalisation (via JournalisationMixin)
        self.journaliser("Mise à jour de la description effectuée.")

    def afficher_historique(self):
        print(f"\nÉtat actuel : {self.description}")
        # Appel de la méthode du mixin
        self.afficher_versions_precedentes()

# --- 3. Exemple d'utilisation ---

try:
    print("=== DÉBUT DU PROGRAMME ===")
    
    # Création d'une tâche valide
    t1 = Tache("Rapport Financier", "Rédiger le brouillon.")
    
    # Première modification
    t1.mettre_a_jour("Relire le brouillon et corriger les fautes.")
    
    # Seconde modification
    t1.mettre_a_jour("Envoyer le rapport final au directeur.")
    
    # Affichage de l'historique
    t1.afficher_historique()

    print("\n=== TEST DE VALIDATION ===")
    # Tentative de création d'une tâche invalide (pour tester le ValidationMixin)
    t2 = Tache("", "Ceci devrait échouer")

except ValueError as e:
    print(f"ERREUR BLOQUANTE : {e}")