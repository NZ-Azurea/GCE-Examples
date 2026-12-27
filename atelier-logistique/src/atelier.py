"""Simulation d'une journée d'expédition, intégralement locale et déterministe.
Les ports de lot utilisent des valeurs JSON : dictionnaires, listes et scalaires."""
from collections import Counter
import json

# stock physique, réserve de sécurité, réassort du matin, zone, masse (g),
# nature, prix de vente (centimes), prix d'achat (centimes)
CATALOGUE = {
    "T01": [25, 3, 10, "A", 420, "standard", 1790, 900],
    "T02": [21, 2, 0, "A", 780, "fragile", 2990, 1700],
    "T03": [18, 3, 6, "B", 950, "standard", 2490, 1200],
    "T04": [14, 2, 0, "B", 1300, "fragile", 4290, 2400],
    "T05": [12, 2, 4, "F", 1500, "froid", 3590, 1800],
    "T06": [32, 4, 8, "C", 250, "standard", 890, 400],
}

# Transporteur, zones desservies, froid, poids maximum (g), délai en jours,
# frais fixes et tarif par kg commencé (centimes), départ limite (minutes).
SERVICES = (
    ["Colis Routier", ["N", "S", "E", "O"], False, 12000, 2, 390, 95, 945],
    ["Express National", ["N", "S", "E", "O"], False, 8000, 1, 650, 140, 1020],
    ["Frigo 24", ["N", "E", "S"], True, 9000, 1, 1150, 180, 975],
    ["Ligne Ouest", ["O"], False, 15000, 3, 280, 65, 900],
    ["Frigo Ouest", ["O"], True, 9000, 2, 1350, 200, 930],
)


def ouvrir_journee():
    """Le manifeste local comprend une réémission et des défauts intentionnels."""
    lignes = []
    for i in range(1, 37):
        article = f"T{1 + (i * 3 + i // 4) % 6:02d}"
        second = f"T{1 + (i * 2 + i // 3) % 6:02d}"
        articles = [[article, 1 + i % 4]]
        if i % 3 == 0:
            articles.append([second, 2])
        if i == 4:
            articles = [["T05", 6]]  # Colis réfrigéré au-delà du poids autorisé.
        if i == 19:
            articles = [["T05", 1]]  # Une urgence vers l'Ouest où le froid prend deux jours.
        if i == 17:
            articles = [["T99", 2]]
        if i == 29:
            articles = [[article, 0]]
        lignes.append({
            "id": f"C{i:03d}", "numero": i, "region": "NSEO"[i % 4],
            "postal": "" if i in (7, 23) else f"{10000 + 137 * i}",
            "paiement": "refuse" if i in (11, 25) else "autorise",
            "express": i % 4 == 0 or i in (13, 19, 30),
            "heure": 480 + (i * 11) % 130,
            "articles": articles,
        })
    lignes.append(dict(lignes[4]))
    return {"manifeste": lignes, "catalogue": CATALOGUE}


def avec_commandes(journee, modifications):
    """Les branches partagent une lecture du lot et publient des états distincts."""
    return journee | {"commandes": {
        cle: commande | modifications.get(cle, {})
        for cle, commande in journee["commandes"].items()
    }}


def commandes_au_statut(journee, statut):
    return [c for c in journee["commandes"].values() if c["statut"] == statut]


# 01 — RECEPTION
def normaliser(journee: dict):
    uniques = {}
    doublons = []
    for reception in journee["manifeste"]:
        cle = reception["id"]
        if cle in uniques:
            doublons.append(cle)
            continue
        quantites = Counter()
        for sku, quantite in reception["articles"]:
            quantites[sku] += quantite
        uniques[cle] = reception | {"articles": dict(quantites), "statut": "recu"}
    return journee | {"commandes": uniques, "doublons": doublons}


def verifier_adresses(journee: dict):
    return {cle: len(c["postal"]) == 5 and c["postal"].isdigit()
            for cle, c in journee["commandes"].items()}


def verifier_paiements(journee: dict):
    return {cle: c["paiement"] == "autorise" for cle, c in journee["commandes"].items()}


def verifier_articles(journee: dict):
    return {cle: all(sku in journee["catalogue"] and q > 0
                    for sku, q in c["articles"].items())
            for cle, c in journee["commandes"].items()}


def arbitrer_reception(journee: dict, adresses: dict, paiements: dict,
                       articles: dict):
    changements = {}
    for cle in journee["commandes"]:
        motifs = [motif for ok, motif in (
            (adresses[cle], "adresse"), (paiements[cle], "paiement"), (articles[cle], "article")
        ) if not ok]
        changements[cle] = {"statut": "rejet" if motifs else "admis", "motifs": motifs}
    return avec_commandes(journee, changements)


def cloturer_reception(journee: dict):
    assert len(journee["manifeste"]) == len(journee["commandes"]) + len(journee["doublons"])
    return journee | {"admis": len(commandes_au_statut(journee, "admis"))}


# 02 — ALLOCATION
def prioriser(journee: dict):
    return [c["id"] for c in sorted(commandes_au_statut(journee, "admis"),
            key=lambda c: (not c["express"], c["heure"], c["id"]))]


def stock_disponible(journee: dict):
    return {sku: donnees[0] - donnees[1] for sku, donnees in journee["catalogue"].items()}


def reserver(journee: dict, priorites: list, disponibilites: dict):
    stock = dict(disponibilites)
    changements = {}
    for cle in priorites:
        articles = journee["commandes"][cle]["articles"]
        complet = all(stock[sku] >= q for sku, q in articles.items())
        if complet:
            for sku, q in articles.items():
                stock[sku] -= q
        changements[cle] = {"statut": "reserve" if complet else "attente_stock"}
    return avec_commandes(journee, changements) | {"stock": stock, "priorites": priorites}


def relancer_apres_reassort(journee: dict):
    stock = {sku: q + journee["catalogue"][sku][2] for sku, q in journee["stock"].items()}
    changements = {}
    for cle in journee["priorites"]:
        commande = journee["commandes"][cle]
        if commande["statut"] != "attente_stock":
            continue
        if all(stock[sku] >= q for sku, q in commande["articles"].items()):
            for sku, q in commande["articles"].items():
                stock[sku] -= q
            changements[cle] = {"statut": "reserve", "reassort": True}
    return avec_commandes(journee, changements) | {"stock": stock}


def isoler_ruptures(journee: dict):
    return avec_commandes(journee, {
        c["id"]: {"statut": "rupture", "motifs": [
            sku for sku, q in c["articles"].items() if journee["stock"][sku] < q]}
        for c in commandes_au_statut(journee, "attente_stock")
    })


def rapprocher_reservations(journee: dict):
    reserve = Counter()
    for c in commandes_au_statut(journee, "reserve"):
        reserve.update(c["articles"])
    for sku, (initial, securite, reassort, *_reste) in journee["catalogue"].items():
        assert journee["stock"][sku] >= 0
        assert journee["stock"][sku] + reserve[sku] == initial - securite + reassort
    return journee | {"quantites_reservees": dict(reserve)}


# 03 — PREPARATION
def affecter_zones(journee: dict):
    return avec_commandes(journee, {
        c["id"]: {"zones": sorted({journee["catalogue"][sku][3] for sku in c["articles"]})}
        for c in commandes_au_statut(journee, "reserve")
    })


def estimer_duree(journee: dict):
    return avec_commandes(journee, {
        c["id"]: {"minutes": 5 + 2 * sum(c["articles"].values()) + 4 * len(c["zones"])}
        for c in commandes_au_statut(journee, "reserve")
    })


def former_vagues(journee: dict):
    return journee | {"vagues": [
        sorted((c["id"] for c in commandes_au_statut(journee, "reserve")
                if c["express"] == express), key=lambda cle: (
                    journee["commandes"][cle]["zones"], cle))
        for express in (True, False)
    ]}


def planifier_equipes(journee: dict):
    equipes = [780, 780]  # 13:00, deux équipes
    changements = {}
    for vague in journee["vagues"]:
        for cle in vague:
            c = journee["commandes"][cle]
            equipe = min(range(2), key=equipes.__getitem__)
            fin = equipes[equipe] + c["minutes"]
            if fin > 960:  # clôture du prélèvement à 16:00
                changements[cle] = {"statut": "report_preparation", "motifs": ["capacite"]}
                continue
            equipes[equipe] = fin
            changements[cle] = {"statut": "planifie", "equipe": equipe + 1, "fin_preparation": fin}
    return avec_commandes(journee, changements) | {"horaires_equipes": equipes}


def prelever(journee: dict):
    changements = {}
    for c in commandes_au_statut(journee, "planifie"):
        quantites = dict(c["articles"])
        if c["numero"] % 5 == 0:
            sku = min(quantites)
            quantites[sku] -= 1
        changements[c["id"]] = {"statut": "preleve", "preleve": quantites}
    return avec_commandes(journee, changements)


def consolider_prelevements(journee: dict):
    return journee | {"lignes_prelevees": sum(len(c["preleve"])
                     for c in commandes_au_statut(journee, "preleve"))}


# 04 — QUALITE
def controler_quantites(journee: dict):
    return {c["id"]: c["articles"] == c["preleve"]
            for c in commandes_au_statut(journee, "preleve")}


def controler_etat(journee: dict):
    return {c["id"]: c["numero"] % 9 != 0
            for c in commandes_au_statut(journee, "preleve")}


def isoler_anomalies(journee: dict, quantites: dict, etat: dict):
    changements = {}
    for c in commandes_au_statut(journee, "preleve"):
        cle = c["id"]
        motifs = [motif for ok, motif in ((quantites[cle], "quantite"),
                   (etat[cle], "endommage")) if not ok]
        changements[cle] = {"statut": "anomalie" if motifs else "conforme", "motifs": motifs}
    return avec_commandes(journee, changements)


def reprendre_ecarts(journee: dict):
    changements = {}
    for c in commandes_au_statut(journee, "anomalie"):
        # Les unités oubliées sont reprises si le délai le permet.
        # Un article endommagé exige une nouvelle inspection le lendemain.
        if c["motifs"] == ["quantite"] and c["fin_preparation"] + 12 <= 960:
            changements[c["id"]] = {"statut": "conforme", "preleve": dict(c["articles"]),
                                     "fin_preparation": c["fin_preparation"] + 12, "reprise": True}
    return avec_commandes(journee, changements)


def bloquer_non_conformes(journee: dict):
    return avec_commandes(journee, {
        c["id"]: {"statut": "blocage_qualite"} for c in commandes_au_statut(journee, "anomalie")
    })


def certifier(journee: dict):
    for c in commandes_au_statut(journee, "conforme"):
        assert c["preleve"] == c["articles"]
    return journee | {"reprises": sum(bool(c.get("reprise")) for c in journee["commandes"].values())}


# 05 — EMBALLAGE
def calculer_poids(journee: dict):
    return {c["id"]: sum(journee["catalogue"][sku][4] * q for sku, q in c["articles"].items())
            for c in commandes_au_statut(journee, "conforme")}


def identifier_contraintes(journee: dict):
    return {c["id"]: sorted({journee["catalogue"][sku][5] for sku in c["articles"]})
            for c in commandes_au_statut(journee, "conforme")}


def choisir_cartons(journee: dict, poids: dict, contraintes: dict):
    changements = {}
    for c in commandes_au_statut(journee, "conforme"):
        cle = c["id"]
        nature = contraintes[cle]
        if "froid" in nature:
            boite, tare, cout = "Isotherme", 700, 490
        elif "fragile" in nature:
            boite, tare, cout = "Renforce", 450, 160
        elif poids[cle] <= 2000:
            boite, tare, cout = "Petit", 120, 55
        else:
            boite, tare, cout = "Grand", 270, 95
        changements[cle] = {"carton": boite, "poids_brut": poids[cle] + tare,
                            "cout_carton": cout, "froid": "froid" in nature}
    return avec_commandes(journee, changements)


def etiqueter(journee: dict):
    return avec_commandes(journee, {
        c["id"]: {"etiquette": f"AT-{c['region']}-{c['id']}",
                   "pret_quai": c["fin_preparation"] + (15 if c["froid"] else 8)}
        for c in commandes_au_statut(journee, "conforme")
    })


def fermer_colis(journee: dict):
    return avec_commandes(journee, {
        c["id"]: {"statut": "emballe"} for c in commandes_au_statut(journee, "conforme")
    })


def enregistrer_consommation(journee: dict):
    colis = commandes_au_statut(journee, "emballe")
    assert len({c["etiquette"] for c in colis}) == len(colis)
    return journee | {"cartons": dict(Counter(c["carton"] for c in colis)),
                      "cout_emballage": sum(c["cout_carton"] for c in colis)}


# 06 — TRANSPORT
def services_compatibles(journee: dict):
    services = {c["id"]: [s for s in SERVICES if c["region"] in s[1] and c["froid"] == s[2]
                         and c["poids_brut"] <= s[3]]
                for c in commandes_au_statut(journee, "emballe")}
    return journee | {"services": services}


def comparer_tarifs(journee: dict):
    return {cle: {s[0]: s[5] + s[6] * ((journee["commandes"][cle]["poids_brut"] + 999) // 1000)
                  for s in liste} for cle, liste in journee["services"].items()}


def verifier_delais(journee: dict):
    return {cle: {s[0]: s[4] + (journee["commandes"][cle]["pret_quai"] > s[7])
                  for s in liste} for cle, liste in journee["services"].items()}


def choisir_transport(journee: dict, tarifs: dict, delais: dict):
    changements = {}
    for c in commandes_au_statut(journee, "emballe"):
        cle = c["id"]
        cible = 1 if c["express"] else 3
        if not tarifs[cle]:
            changements[cle] = {"statut": "sans_transport", "motifs": ["compatibilite"]}
            continue
        # Tenir la promesse, sinon minimiser le retard. Départage au tarif.
        choix = min(tarifs[cle], key=lambda s: (delais[cle][s] > cible,
            max(0, delais[cle][s] - cible), tarifs[cle][s], s))
        service = next(s for s in SERVICES if s[0] == choix)
        changements[cle] = {"transport": choix, "fret": tarifs[cle][choix],
                            "delai": delais[cle][choix], "cible": cible, "limite": service[7]}
    return avec_commandes(journee, changements)


def fermer_quais(journee: dict):
    return avec_commandes(journee, {
        c["id"]: {"statut": "expedie" if c["pret_quai"] <= c["limite"] else "report_transport"}
        for c in commandes_au_statut(journee, "emballe")
    })


def emettre_bordereau(journee: dict):
    expedies = commandes_au_statut(journee, "expedie")
    return journee | {"bordereau": {c["id"]: c["transport"] for c in expedies}}


# 07 — FINANCE
def chiffrer_ventes(journee: dict):
    return {c["id"]: sum(journee["catalogue"][sku][6] * q for sku, q in c["articles"].items())
            for c in commandes_au_statut(journee, "expedie")}


def chiffrer_marchandises(journee: dict):
    return {c["id"]: sum(journee["catalogue"][sku][7] * q for sku, q in c["articles"].items())
            for c in commandes_au_statut(journee, "expedie")}


def chiffrer_fret(journee: dict):
    return {c["id"]: c["fret"] for c in commandes_au_statut(journee, "expedie")}


def chiffrer_penalites(journee: dict):
    return {c["id"]: 700 for c in commandes_au_statut(journee, "expedie") if c["delai"] > c["cible"]}


def calculer_marge(journee: dict, ventes: dict, marchandises: dict,
                   fret: dict, penalites: dict):
    compte = {
        "ventes": sum(ventes.values()), "marchandises": sum(marchandises.values()),
        "fret": sum(fret.values()), "emballage": journee["cout_emballage"],
        "avoirs": sum(penalites.values()),
    }
    compte["marge"] = compte["ventes"] - sum(compte[k] for k in ("marchandises", "fret", "emballage", "avoirs"))
    return journee | {"comptes": compte}


def rapprocher_factures(journee: dict):
    compte = journee["comptes"]
    assert sum(c["fret"] for c in commandes_au_statut(journee, "expedie")) == compte["fret"]
    assert compte["ventes"] == compte["marchandises"] + compte["fret"] + compte["emballage"] + compte["avoirs"] + compte["marge"]
    return journee | {"controle_finance": True}


# 08 — PILOTAGE
def bilan_statuts(journee: dict):
    return dict(sorted(Counter(c["statut"] for c in journee["commandes"].values()).items()))


def bilan_service(journee: dict):
    expedies = commandes_au_statut(journee, "expedie")
    return {"expediees": len(expedies), "dans_delai": sum(c["delai"] <= c["cible"] for c in expedies),
            "express_expediees": sum(c["express"] for c in expedies),
            "transporteurs": dict(sorted(Counter(journee["bordereau"].values()).items()))}


def bilan_stock(journee: dict):
    envoyees = Counter()
    for c in commandes_au_statut(journee, "expedie"):
        envoyees.update(c["articles"])
    return {sku: {"disponible": journee["stock"][sku],
                  "reserve_non_expedie": journee["quantites_reservees"].get(sku, 0) - envoyees[sku],
                  "expedie": envoyees[sku]}
            for sku in sorted(journee["catalogue"])}


def bilan_finance(journee: dict):
    assert journee["controle_finance"]
    return dict(journee["comptes"])


def verifier_conservation(journee: dict, statuts: dict, stock: dict):
    assert sum(statuts.values()) == len(journee["commandes"])
    assert len(journee["commandes"]) + len(journee["doublons"]) == len(journee["manifeste"])
    for sku, data in stock.items():
        initial, securite, reassort, *_ = journee["catalogue"][sku]
        assert sum(data.values()) == initial - securite + reassort
    return {"ok": True}


def composer_bilan(journee: dict, statuts: dict, service: dict,
                   stock: dict, finance: dict, valide: dict):
    assert valide["ok"]
    return {
        "receptions": len(journee["manifeste"]), "commandes": len(journee["commandes"]),
        "doublons": len(journee["doublons"]), "admis": journee["admis"],
        "statuts": statuts, "service": service, "stock": stock,
        "finance_centimes": finance, "cartons": journee["cartons"], "reprises": journee["reprises"],
        "controle": "OK",
    }


def publier_resume(bilan: dict) -> str:
    """Sortie publique recoupable avec l'oracle local."""
    return json.dumps(bilan, ensure_ascii=False, sort_keys=True)


def matrice_statuts(bilan: dict):
    """Matrice compacte pour observer les issues de fin de journée."""
    statuts = ("rejet", "rupture", "report_preparation", "blocage_qualite",
               "sans_transport", "report_transport", "expedie")
    return [[bilan["statuts"].get(statut, 0)] for statut in statuts]
