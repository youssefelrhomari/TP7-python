import json
from datetime import datetime

# --- 1. Définition des Mixins (Comportements réutilisables) ---

class Serializable:
    """Mixin pour la sérialisation JSON."""
    def to_json(self):
        # On utilise default=str pour gérer les objets datetime non sérialisables par défaut
        return json.dumps(self.__dict__, default=str, indent=4)

    @classmethod
    def from_json(cls, json_str):
        data = json.loads(json_str)
        # Attention : cela suppose que les clés JSON correspondent aux arguments du __init__
        # Pour les besoins de l'exercice, on filtre les clés qui ne sont pas dans __init__ si nécessaire
        # Ici, on passe simplement le dictionnaire dépaqueté.
        return cls(**data)

class Historisable:
    """Mixin pour gérer l'historique des états."""
    def __init__(self):
        # On utilise un nom privé (_historique) pour éviter de le sérialiser dans to_json
        self._historique = []

    def enregistrer_etat(self):
        # IMPORTANT : On copie le dict pour figer l'état à l'instant T
        # On exclut l'historique lui-même pour éviter une récursion infinie
        etat_actuel = {k: v for k, v in self.__dict__.items() if k != '_historique'}
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._historique.append((timestamp, etat_actuel))

    def afficher_historique(self):
        print(f"--- Historique des modifications ---")
        for date, etat in self._historique:
            print(f"[{date}] {etat}")

class Journalisable:
    """Mixin pour le logging."""
    def journaliser(self, message):
        print(f"[Journal] {datetime.now().strftime('%H:%M:%S')} : {message}")

class Horodatable:
    """Mixin pour gérer les timestamps de création et mise à jour."""
    def __init__(self):
        self.date_creation = datetime.now()
        self.date_maj = datetime.now()

    def mettre_a_jour_timestamp(self):
        self.date_maj = datetime.now()

class ExportableCSV:
    """Mixin pour exporter les données en format CSV simple."""
    def to_csv(self):
        # Récupère les valeurs sous forme de chaîne, séparées par des points-virgules
        # On exclut les listes ou objets complexes (comme _historique)
        valeurs = [str(v) for k, v in self.__dict__.items() if not isinstance(v, (list, dict))]
        return ";".join(valeurs)

# --- 2. Classes Métiers (Composition des Mixins) ---

# Une classe de base pour regrouper les mixins communs et simplifier les signatures
class ObjetMetier(Serializable, Historisable, Journalisable, Horodatable, ExportableCSV):
    def __init__(self):
        Historisable.__init__(self)
        Horodatable.__init__(self)

class Contrat(ObjetMetier):
    def __init__(self, id, description):
        super().__init__() # Initialise tous les mixins via ObjetMetier
        self.id = id
        self.description = description

    def modifier(self, nouvelle_desc):
        self.enregistrer_etat() # Sauvegarde l'état AVANT modif
        self.description = nouvelle_desc
        self.mettre_a_jour_timestamp()
        self.journaliser(f"Contrat {self.id} modifié.")

class Commande(ObjetMetier):
    def __init__(self, ref, montant):
        super().__init__()
        self.ref = ref
        self.montant = montant

    def changer_montant(self, nouveau_montant):
        self.enregistrer_etat()
        self.montant = nouveau_montant
        self.mettre_a_jour_timestamp()
        self.journaliser(f"Commande {self.ref} : montant changé à {nouveau_montant}€")

class Client(ObjetMetier):
    def __init__(self, nom, email):
        super().__init__()
        self.nom = nom
        self.email = email

# --- 3. Scénario d'exécution ---

print("=== TEST SUR CONTRAT ===")
c = Contrat(101, "Contrat Initial")
c.modifier("Contrat Révisé (V2)")
print(f"CSV Contrat : {c.to_csv()}")

print("\n=== TEST SUR COMMANDE ===")
cmd = Commande("CMD-2025-A", 500.00)
cmd.changer_montant(450.00)
cmd.changer_montant(420.00) # Une autre modif pour peupler l'historique

# Affichage de l'historique de la commande
cmd.afficher_historique()

# Sérialisation JSON de la commande (état final)
print("\nJSON Commande (Final) :")
print(cmd.to_json())

print("\n=== TEST EXPORT CSV CLIENT ===")
cli = Client("Alice Dupont", "alice@email.com")
print(f"CSV Client : {cli.to_csv()}")