import ctypes
import functools
import json
from pathlib import Path


@functools.lru_cache(maxsize=1)
def _pont():
    chemin = Path(__file__).resolve().parents[1] / "lib" / "bilan_eau.dll"
    fonction = ctypes.CDLL(str(chemin)).volume_mesure
    fonction.argtypes = [ctypes.c_int64, ctypes.c_int64]
    fonction.restype = ctypes.c_int64
    return fonction


def volume_mesure(lot):
    return {**lot, "mesure": _pont()(lot["index"], lot["jour"])}


def jour_reference():
    return 17


def ouvrir_registre(jour):
    return {"jour": jour}


def seuil_mesure(lot):
    return {**lot, "plafond": 1120 + 13 * (lot["index"] % 9)}


def volume_retenu(lot):
    return {**lot, "retenu": min(lot["mesure"], lot["plafond"])}


def volume_ecarte(lot):
    return {**lot, "ecarte": lot["mesure"] - lot["retenu"]}


def reception_secours(lot):
    return {**lot, "secours": 44 if lot["index"] % 5 == 0 else 0}


def volume_brut(lot):
    return {**lot, "brut": lot["retenu"] + lot["secours"]}


def lavage_filtres(lot):
    return {**lot, "lavage": lot["brut"] // 29}


def prise_echantillon(lot):
    return {**lot, "echantillon": 2 + lot["index"] % 3}


def volume_filtre(lot):
    return {**lot, "filtre": lot["brut"] - lot["lavage"] - lot["echantillon"]}


def purge_securite(lot):
    return {**lot, "purge": max(0, lot["ecarte"] // 3)}


def volume_potable(lot):
    return {**lot, "potable": lot["filtre"] - lot["purge"]}


def reserver_incendie(lot):
    return {**lot, "incendie": 110 + 5 * (lot["index"] % 4)}


def echapper_fuites(lot):
    return {**lot, "fuites": lot["potable"] * (5 + lot["index"] % 3) // 100}


def volume_disponible(lot):
    return {**lot, "disponible": lot["potable"] - lot["incendie"] - lot["fuites"]}


def demande_essentielle(lot):
    return {**lot, "essentielle": 540 + 11 * lot["index"] % 239}


def livrer_prioritaires(lot):
    return {**lot, "prioritaires": min(lot["essentielle"], lot["disponible"])}


def demande_ordinaire(lot):
    return {**lot, "ordinaire": 200 + 17 * lot["index"] % 278}


def livrer_ordinaire(lot):
    return {**lot, "livre_ordinaire": min(lot["ordinaire"], lot["disponible"] - lot["prioritaires"])}


def mettre_en_stock(lot):
    return {**lot, "stock": lot["disponible"] - lot["prioritaires"] - lot["livre_ordinaire"]}


def qualifier_deficit(lot):
    return {**lot, "deficit": lot["essentielle"] + lot["ordinaire"] - lot["prioritaires"] - lot["livre_ordinaire"]}


def energie_pompage(lot):
    return {**lot, "energie": lot["brut"] * (7 + lot["index"] % 4) // 10}


def cout_traitement(lot):
    return {**lot, "cout": 3 * lot["energie"] + 2 * lot["potable"]}


def controler_bilan(lot):
    consommation = sum(lot[cle] for cle in ("lavage", "echantillon", "purge", "incendie", "fuites", "prioritaires", "livre_ordinaire", "stock"))
    if lot["mesure"] + lot["secours"] != lot["ecarte"] + consommation:
        raise ValueError(f"Secteur {lot['index']}: bilan d'eau divergent")
    return {**lot, "conservation": consommation}


def corriger_jour(jour):
    return jour + 1


def choisir_circuit(jour):
    return jour % 2


def appliquer_tarif_normal(jour):
    return 2 * jour


def appliquer_tarif_secours(jour):
    return 3 * jour


def lendemain(jour):
    return jour + 1


def collecter_district(s1, s2, s3, s4, s5, s6):
    return [s1, s2, s3, s4, s5, s6]


def consolider(d1, d2, d3, d4, d5, d6, normal, secours):
    secteurs = [s for district in (d1, d2, d3, d4, d5, d6) for s in district]
    if [s["index"] for s in secteurs] != list(range(36)):
        raise ValueError("Il faut exactement une relève pour chacun des 36 secteurs")
    mesures = {cle: sum(s[cle] for s in secteurs) for cle in secteurs[0] if cle not in ("index", "jour")}
    return {"jour": secteurs[0]["jour"], "secteurs": secteurs, "totaux": mesures,
            "tarifs": [normal, secours]}


def publier(bilan):
    return json.dumps(bilan, sort_keys=True, separators=(",", ":"))


def disponibilites(bilan):
    return [[s["disponible"] for s in bilan["secteurs"][rang:rang + 6]] for rang in range(0, 36, 6)]


def deficits(bilan):
    return [[s["deficit"] for s in bilan["secteurs"][rang:rang + 6]] for rang in range(0, 36, 6)]


def secteur_01(jour):
    return {"index": 0, "jour": jour["jour"]}


def secteur_02(jour):
    return {"index": 1, "jour": jour["jour"]}


def secteur_03(jour):
    return {"index": 2, "jour": jour["jour"]}


def secteur_04(jour):
    return {"index": 3, "jour": jour["jour"]}


def secteur_05(jour):
    return {"index": 4, "jour": jour["jour"]}


def secteur_06(jour):
    return {"index": 5, "jour": jour["jour"]}


def secteur_07(jour):
    return {"index": 6, "jour": jour["jour"]}


def secteur_08(jour):
    return {"index": 7, "jour": jour["jour"]}


def secteur_09(jour):
    return {"index": 8, "jour": jour["jour"]}


def secteur_10(jour):
    return {"index": 9, "jour": jour["jour"]}


def secteur_11(jour):
    return {"index": 10, "jour": jour["jour"]}


def secteur_12(jour):
    return {"index": 11, "jour": jour["jour"]}


def secteur_13(jour):
    return {"index": 12, "jour": jour["jour"]}


def secteur_14(jour):
    return {"index": 13, "jour": jour["jour"]}


def secteur_15(jour):
    return {"index": 14, "jour": jour["jour"]}


def secteur_16(jour):
    return {"index": 15, "jour": jour["jour"]}


def secteur_17(jour):
    return {"index": 16, "jour": jour["jour"]}


def secteur_18(jour):
    return {"index": 17, "jour": jour["jour"]}


def secteur_19(jour):
    return {"index": 18, "jour": jour["jour"]}


def secteur_20(jour):
    return {"index": 19, "jour": jour["jour"]}


def secteur_21(jour):
    return {"index": 20, "jour": jour["jour"]}


def secteur_22(jour):
    return {"index": 21, "jour": jour["jour"]}


def secteur_23(jour):
    return {"index": 22, "jour": jour["jour"]}


def secteur_24(jour):
    return {"index": 23, "jour": jour["jour"]}


def secteur_25(jour):
    return {"index": 24, "jour": jour["jour"]}


def secteur_26(jour):
    return {"index": 25, "jour": jour["jour"]}


def secteur_27(jour):
    return {"index": 26, "jour": jour["jour"]}


def secteur_28(jour):
    return {"index": 27, "jour": jour["jour"]}


def secteur_29(jour):
    return {"index": 28, "jour": jour["jour"]}


def secteur_30(jour):
    return {"index": 29, "jour": jour["jour"]}


def secteur_31(jour):
    return {"index": 30, "jour": jour["jour"]}


def secteur_32(jour):
    return {"index": 31, "jour": jour["jour"]}


def secteur_33(jour):
    return {"index": 32, "jour": jour["jour"]}


def secteur_34(jour):
    return {"index": 33, "jour": jour["jour"]}


def secteur_35(jour):
    return {"index": 34, "jour": jour["jour"]}


def secteur_36(jour):
    return {"index": 35, "jour": jour["jour"]}
