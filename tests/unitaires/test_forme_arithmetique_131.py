"""Tests de l'outil `outils/forme_arithmetique_131.py` (#288, rang 3 de la ligne 17 bis).

Chaîne courte (neuf trajectoires de 240 pas, une mesure pour tout le module) : empreinte du pied,
absence de verdict, codes de sortie, et preuve que l'outil déroule bien la forme (A) de BC2. Les valeurs
à 14 228 pas ne sont pas reproduites dans la batterie (constat daté, forme que le moteur n'exécute plus) ;
la fidélité de la copie du bloc 8 sur 720 pas est jugée par `test_131_k2_copie_du_bloc_8_au_bit`
(`tests/invariants/test_socle_complet.py`).
"""

import dataclasses
import hashlib
import importlib.util
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
PIED = "SHA-256 de la sortie (lignes précédentes) : "


@pytest.fixture(scope="module")
def outil():
    nom = "forme_arithmetique_131"
    spec = importlib.util.spec_from_file_location(nom, RACINE / "outils" / f"{nom}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[nom] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def mesure(outil):
    return outil.mesurer(court=True)


def _sortie(outil, mesure, monkeypatch, capsys, *options):
    """(lignes de la sortie standard, code) de `main` sur une mesure donnée."""
    monkeypatch.setattr(outil, "mesurer", lambda court: mesure)
    code = outil.main(list(options))
    return capsys.readouterr().out.splitlines(), code


def test_chaine_courte_sans_verdict_et_empreinte_du_pied(outil, mesure, monkeypatch, capsys):
    """Neuf trajectoires sans arrêt, « aucun verdict », K4 publié sans être jugé, code 0 sous
    `--strict` ; l'empreinte du pied est celle des lignes imprimées avant elle, avec ou sans
    `--strict`."""
    assert len(mesure.trajectoires) == 9
    assert all(t.arret is None for t in mesure.trajectoires.values())
    lignes, code = _sortie(outil, mesure, monkeypatch, capsys, "--court", "--strict")
    assert code == 0
    assert any("aucun verdict" in x for x in lignes)
    assert any(x.startswith("#131, K4 :") for x in lignes) and "K4 non jugé (mode court)" in lignes
    assert any("forme historique, non exécutée par le moteur" in x for x in lignes)
    # Bloc de mesure (A), raison d'être de l'outil, annoncé sans portée à cet horizon.
    bloc = next(i for i, x in enumerate(lignes) if x.startswith("#131, point 2, forme (A)"))
    assert lignes[bloc - 1] == "classification et arrivée ci-dessous sans portée à H = 240 pas (mode court)"
    assert sum("J_H − J_H,c = " in x for x in lignes[bloc:]) == 6
    assert any("nulles aux deux états" in x for x in lignes[bloc:])
    corps = "".join(x + "\n" for x in lignes[:-1])
    assert lignes[-1] == PIED + hashlib.sha256(corps.encode("utf-8")).hexdigest()
    assert _sortie(outil, mesure, monkeypatch, capsys, "--court") == (lignes, 0)


def test_l_outil_deroule_la_forme_arithmetique(outil, mesure):
    """Sur les six essais, l'identité télescopique ne se ferme (1e−11, seuil de K3) qu'avec le terme
    de Jensen, propre à (A) ; sans lui, son résidu dépasse 1e−6 en valeur absolue (mesuré : 2e−5 à
    2e−4). Échoue si l'outil déroule (L), forme du moteur."""
    _, complet = outil.modules()
    essais = {cle: t for cle, t in mesure.trajectoires.items() if cle[2] != 0.0}
    assert len(essais) == 6
    for (forme, lam, delta), t in essais.items():
        p_0 = mesure.trajectoires[forme, lam, 0.0].prix[13]
        avec = complet._residu_telescopique(t, complet.ARITHMETIQUE, p_0, mesure.fin)
        sans = complet._residu_telescopique(t, complet.LOG, p_0, mesure.fin)
        assert abs(avec) <= complet.SEUIL_K3, (lam, delta, avec)
        assert abs(sans) > 1e-6, (lam, delta, sans)


def _avec_arret(mesure):
    cle, t = next(iter(mesure.trajectoires.items()))
    tronquee = t._replace(prix=t.prix[:13 + 5], r_hat=t.r_hat[:6], arret=ValueError("injecté"))
    return dataclasses.replace(mesure, trajectoires={**mesure.trajectoires, cle: tronquee})


def _avec_residu(mesure):
    cle, t = next(iter(mesure.trajectoires.items()))
    decalee = t._replace(r_hat=[*t.r_hat[:-1], t.r_hat[-1] + 1e-9])
    return dataclasses.replace(mesure, trajectoires={**mesure.trajectoires, cle: decalee})


@pytest.mark.parametrize("alterer, controle", [
    (_avec_arret, "K1"),
    (lambda m: dataclasses.replace(m, ecart_k2=3), "K2"),
    (_avec_residu, "K3"),
    # Horizon court jugé comme un horizon long : l'arrivée n'est pas atteinte.
    (lambda m: dataclasses.replace(m, court=False), "K4"),
], ids=["K1", "K2", "K3", "K4"])
def test_controle_non_tenu_non_concluant(outil, mesure, monkeypatch, capsys, alterer, controle):
    """Chaque contrôle non tenu est nommé, sans exception : code 2 sous `--strict`, 0 sinon."""
    alteree = alterer(mesure)
    lignes, code = _sortie(outil, alteree, monkeypatch, capsys, "--strict")
    assert code == 2
    assert f"Validité de la mesure : non concluant : {controle}" in lignes
    assert _sortie(outil, alteree, monkeypatch, capsys) == (lignes, 0)


def test_mesure_interrompue_non_concluante(outil, monkeypatch, capsys):
    """Une exception pendant la mesure donne « non concluant », code 2 sous `--strict`, 0 sinon."""
    def interrompre(court):
        raise RuntimeError("injectée")
    monkeypatch.setattr(outil, "mesurer", interrompre)
    assert outil.main(["--strict"]) == 2
    assert "non concluant (mesure interrompue : RuntimeError : injectée)" in capsys.readouterr().out
    assert outil.main([]) == 0
