import hashlib
import json
import sys
from pathlib import Path


def verifier():
    jour = 20  # 17 au relevé initial, puis trois journées de calage.
    secteurs = []
    for i in range(36):
        mesure = 940 + (37*i + 23*jour) % 420
        plafond = 1120 + 13*(i % 9)
        retenu = min(mesure, plafond)
        perdu = mesure - retenu
        appoint = 44 * (i % 5 == 0)
        brut = retenu + appoint
        lavage, echantillon, purge = brut//29, 2 + i%3, perdu//3
        filtre = brut - (lavage + echantillon)
        potable = filtre - purge
        incendie, fuites = 110 + 5*(i%4), potable*(5 + i%3)//100
        net = potable - (incendie + fuites)
        essentiel, ordinaire = 540 + (11*i)%239, 200 + (17*i)%278
        prioritaire = min(essentiel, net)
        ordinaire_livre = min(ordinaire, net - prioritaire)
        stock = net - (prioritaire + ordinaire_livre)
        energie = brut*(7 + i%4)//10
        secteurs.append(dict(
            index=i, jour=jour, mesure=mesure, plafond=plafond, retenu=retenu, ecarte=perdu,
            secours=appoint, brut=brut, lavage=lavage, echantillon=echantillon, filtre=filtre,
            purge=purge, potable=potable, incendie=incendie, fuites=fuites, disponible=net,
            essentielle=essentiel, prioritaires=prioritaire, ordinaire=ordinaire,
            livre_ordinaire=ordinaire_livre, stock=stock,
            deficit=(essentiel - prioritaire) + (ordinaire - ordinaire_livre),
            energie=energie, cout=3*energie + 2*potable, conservation=brut,
        ))
    totaux = {cle: sum(s[cle] for s in secteurs) for cle in secteurs[0].keys() - {"index", "jour"}}
    return {"jour": jour, "secteurs": secteurs, "totaux": totaux, "tarifs": [40, 63]}


def verify_manifest(root):
    project = json.loads((root / "project.gce.json").read_bytes())
    views, total = 0, 0
    source_hash = "sha256:" + hashlib.sha256((root / "src/desserte.py").read_bytes()).hexdigest()
    for graph in [project, *(child["project"] for child in project["ownedProjects"])]:
        bundle, shared = graph["graphBundle"], graph["xSharedView"]
        nodes = {n["id"]: n for n in bundle["graph"]["nodes"]}
        definitions = {d["id"]: d for d in bundle["definitions"]}
        sinks = {p["nodeId"] for cap in graph["publicInterface"]["capabilities"]
                 for p in cap["ports"] if p["direction"] == "output"}
        displays = {n["id"] for n in nodes.values() if n["definition"]["id"] == "gce.ui.display_snapshot"}
        views += len(displays)
        for record in graph["sourceBindings"]:
            assert record["xCallableBinding"]["sourceHash"] == source_hash
        for edge in bundle["graph"]["edges"]:
            for key, direction in (("source", "output"), ("target", "input")):
                endpoint = edge[key]
                definition = definitions[nodes[endpoint["nodeId"]]["definition"]["id"]]
                assert any(p["id"] == endpoint["portId"] and p["direction"] == direction
                           for p in definition["ports"]), edge
        members = {member for frame in shared["backplates"] for member in frame["members"]}
        assert set(nodes) == set(shared["nodes"]) and members.issubset(nodes)
        reached = sinks | displays
        while True:
            expanded = reached | {edge["source"]["nodeId"] for edge in bundle["graph"]["edges"]
                                  if edge["target"]["nodeId"] in reached}
            if expanded == reached:
                break
            reached = expanded
        assert reached == set(nodes), set(nodes) - reached
        total += len(nodes)
    assert total == 1001 and views == 2
    print(f"{total} blocs joignables depuis une sortie ou une vue, {views} matrices")


if __name__ == "__main__":
    expected = verifier()
    if sys.argv[1:] and Path(sys.argv[1]).is_dir():
        verify_manifest(Path(sys.argv[1]))
        for arg in sys.argv[2:]:
            log = Path(arg).read_text(encoding="utf-8-sig")
            results = [line.removeprefix("output summary ") for line in log.splitlines()
                       if line.startswith("output summary ")]
            assert results and all(json.loads(result) == expected for result in results), arg
            assert "status=Succeeded views=2" in log, arg
            print(f"{arg}: {len(results)} exécution conforme à l'oracle complet")
    else:
        print(json.dumps(expected, ensure_ascii=False, sort_keys=True, indent=2))
