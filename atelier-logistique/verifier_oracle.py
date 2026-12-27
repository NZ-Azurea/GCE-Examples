"""Vérification locale du résultat métier, sans importer GCE."""
import json
from pathlib import Path
from src import atelier as a


def jouer():
    journee = a.normaliser(a.ouvrir_journee())
    journee = a.cloturer_reception(a.arbitrer_reception(
        journee, a.verifier_adresses(journee),
        a.verifier_paiements(journee), a.verifier_articles(journee)))
    journee = a.reserver(journee, a.prioriser(journee), a.stock_disponible(journee))
    journee = a.rapprocher_reservations(a.isoler_ruptures(a.relancer_apres_reassort(journee)))
    journee = a.former_vagues(a.estimer_duree(a.affecter_zones(journee)))
    journee = a.consolider_prelevements(a.prelever(a.planifier_equipes(journee)))
    journee = a.isoler_anomalies(journee, a.controler_quantites(journee), a.controler_etat(journee))
    journee = a.certifier(a.bloquer_non_conformes(a.reprendre_ecarts(journee)))
    journee = a.choisir_cartons(journee, a.calculer_poids(journee), a.identifier_contraintes(journee))
    journee = a.enregistrer_consommation(a.fermer_colis(a.etiqueter(journee)))
    journee = a.services_compatibles(journee)
    journee = a.choisir_transport(journee, a.comparer_tarifs(journee), a.verifier_delais(journee))
    journee = a.emettre_bordereau(a.fermer_quais(journee))
    journee = a.calculer_marge(journee, a.chiffrer_ventes(journee), a.chiffrer_marchandises(journee),
                               a.chiffrer_fret(journee), a.chiffrer_penalites(journee))
    journee = a.rapprocher_factures(journee)
    statuts = a.bilan_statuts(journee)
    stock = a.bilan_stock(journee)
    return a.composer_bilan(journee, statuts, a.bilan_service(journee), stock,
                           a.bilan_finance(journee), a.verifier_conservation(journee, statuts, stock))


if __name__ == "__main__":
    attendu = json.loads(Path(__file__).with_name("oracle.json").read_text(encoding="utf-8"))
    resultat = jouer()
    assert resultat == attendu
    assert a.matrice_statuts(resultat) == [[6], [4], [5], [2], [1], [3], [15]]
    print("Bilan complet conforme à l'oracle local.")
