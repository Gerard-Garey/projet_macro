"""Registre des valeurs mesurées liées au texte de la spécification (#301 ; décision CV-49 du
mainteneur du 25/12/2026, « Verdicts + relevé »).

Une seule liste, lue des deux côtés :
- **mesure** : la fixture `publier` (`conftest.py`) compare, à la fin de chaque test cité, la valeur
  qu'il a publiée au littéral du registre, à l'arrondi publié (`comparer` d'`outils/
  etat_stationnaire.py`) ; un écart, ou une ligne publiée introuvable, est une erreur du test. À la
  collecte d'un fichier entier (ni `::`, ni `--lf`), un lien est refusé s'il ne désigne pas exactement
  un cas de test, si ce test ne demande pas `publier`, ou s'il est marqué en échec attendu, ce qui masquerait l'écart ;
- **texte** : `tests/unitaires/test_valeurs_liees.py` cherche le littéral hors `\\barre{…}` dans la
  section nommée de la spécification, par les fonctions de lecture de `test_etat_stationnaire.py`.

**Portée** : les seules valeurs qui portent un verdict ou une phrase ; les autres « Mesures
publiées » que cite la spécification sont suivies par le seul relevé, `outils/releve_des_mesures.py`,
qui ne lit pas le texte. **Exclus** : les résidus d'arrondi,
qui changent avec le processeur. **Limite déclarée** : une valeur sans phrase est cherchée dans toute
sa section et une seule occurrence suffit ; une répétition restée périmée ailleurs dans la section
n'est pas vue.

**Valeur en attente de republication** : `A_REPUBLIER` nomme les liens dont la mesure ne reproduit plus
le littéral, encore celui du texte, avec les valeurs mesurées ; `MOTIFS_PERIMES`, ceux dont la ligne publiée
n'a plus la forme que lit le motif, avec la ligne d'aujourd'hui et la raison. L'écart y est attendu,
strictement, et la mesure comparée à celle du registre : une autre valeur, une ligne absente, ou un lien qui
reproduit de nouveau le littéral (marque à retirer) est une erreur. C'est l'échec
attendu d'un lien ; le test qui mesure, lui, garde son verdict et n'est pas marqué.

**Republier** : corriger ici le littéral et dans le texte la valeur, et retirer la marque, dans un même commit de
republication (`CLAUDE.md`, « Git et GitHub »).

Champs de `Lien` :
- `fichier`, `fonction`, `cas` : le test qui mesure (`cas` : ses paramètres, sous-ensemble) ;
- `motif` : expression régulière d'une seule ligne publiée par ce test, titre compris, un groupe par
  valeur ;
- `valeurs` : littéraux dans l'écriture du texte (virgule décimale, signe « - » d'une valeur
  négative), mantisse seule pour une puissance de dix ;
- `echelle` : facteur de la mesure publiée au littéral (1e5 pour une mantisse de 10⁻⁵, 100 pour un
  pourcentage) ;
- `textes` : (label de section ou de tableau, phrases). Sans phrase, chaque valeur se lit seule dans
  la section ; avec phrases, chacune y figure, `{0}`, `{1}`… étant les valeurs, et chaque valeur
  figure dans l'une d'elles : forme employée pour un nombre court (un pas), qui se lirait n'importe
  où. Une phrase s'écrit sans « $ », avec « , » pour « {,} » et une espace pour « \\, ».
"""

import re
from typing import NamedTuple


class Lien(NamedTuple):
    fichier: str
    fonction: str
    cas: dict
    motif: str
    valeurs: tuple[str, ...]
    textes: tuple[tuple[str, tuple[str, ...]], ...]
    echelle: float | tuple[float, ...] = 1.0


NOMBRE = r"([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)"  # nombre décimal publié par un test
CIBLES = (0.0, 0.02, 0.10)


def _aux_trois_cibles(fichier, fonction, motif, valeurs, textes, echelle=1.0, **cas):
    """Un lien par cible π* ∈ {0 ; 2 ; 10 %}, une valeur chacun."""
    return [Lien(fichier, fonction, {**cas, "pi": pi}, motif, (v,), textes, echelle)
            for pi, v in zip(CIBLES, valeurs, strict=True)]


class Cas(NamedTuple):
    """Cas de test collecté, tel que le contrôle de collecte le lit."""

    fichier: str
    fonction: str
    parametres: dict
    publie: bool  # demande la fixture `publier`
    echec_attendu: bool  # porte une marque `xfail`


def _seules(*labels):
    return tuple((label, ()) for label in labels)


_BORNES, _COMPLET = "test_bornes_sous_chocs.py", "test_socle_complet.py"
_I1, _J3D1 = "test_i1_fiches_2_a_5_et_9.py", "test_stationnarite_j3d1.py"
_MENAGES, _INVEST = "test_menages.py", "test_investissement.py"
_BOUCLE = "test_boucle_t3_bc3.py"

_T87 = "test_87_depots_des_entreprises_par_phase_sous_chocs"
_T154 = "test_154_plafond_de_E1_et_rationnement_par_E6_sous_un_placement_rate"
_T219 = "test_219_retour_apres_un_compte_du_tresor_vide"
_T219_VI = "test_219_taux_directeur_sous_t2_publie_sans_verdict"
_CLIQUET = "test_cliquet_de_l_encaisse_egale_a_un_pas_de_paiements"
_CAISSE = "test_caisse_retour_apres_moins_cinq_pour_cent_publie_a_52"
_E2 = "test_i1_e2_borne_de_l_emploi_sous_une_depense_accrue"
_E3 = "test_i1_e3_alternance_etendue_apres_une_impulsion_de_depense"
_E4 = "test_i1_e4_persistance_comptee_depuis_le_pic"
_ARRIVEE = "test_c_arrivee_independante_de_la_vitesse"
_PLACEMENT = "test_placement_rate_de_moitie_sur_un_tour"
_CANAUX = "test_propension_et_canaux_du_budget_a_la_calibration"
_S = "sec:finances_publiques-conditions"

# Cliquet : croissances de la dépense visée et marges du pas précédent, pas 15 à 20, en 10⁻³.
_CROISSANCES = ("1,000", "1,568", "1,944", "2,130", "2,183", "2,166")
_MARGES = ("0,016", "0,030", "0,008", "0,461", "1,180", "1,970")


def _suite(valeurs):
    return ", ".join(valeurs[:-1]) + f" et {valeurs[-1]} \\cdot 10^{{{{-3}}}}"


LIENS = (
    # Caisse des entreprises et dépôts par phase (#87)
    *_aux_trois_cibles(_BORNES, _T87, rf"min_t m_t = .* = {NOMBRE} \(pas 12, phase 4\)",
                       ("0,025151", "0,031579", "0,053165"), _seules("sec:cadre-caisse"),
                       scenario="θ_G × 0,95 (demande autonome −5 %)"),
    # Borne N ≤ N^pa (#114, I1-e2 ; #154)
    Lien(_I1, _E2, {"pi": 0.02}, r"f = 1\.20 : .* actif aux pas (\d+) à (\d+) ", ("4", "12"), (
        ("sec:travail-conditions", ("active aux pas {0} à {1} à \\pi^\\ast = 2 %",)),
        ("tab:criteres-j3", ("à \\pi^\\ast = 2 %, la borne est active aux pas {0} à {1} et ne se "
                             "réactive pas",)),
        ("tab:instabilites", ("la borne est active aux pas {0} à {1} et ne se réactive pas",)))),
    *(Lien(_BORNES, _T154, {"theta_Tr": theta, "part": 1.0, "pi": pi},
           r"dans le contrôle aux pas (\d+) à (\d+) \(\d+ pas\)$", v,
           (("sec:travail-emploi", (phrase,)),))
      for theta, v, phrase in (
          (0.1, ("4", "22"), "aux pas {0} à {1} pour \\theta_{{\\mathit{{Tr}}}} = 0,1"),
          (0.2, ("3", "23"), "{0} à {1} pour 0,2"), (0.3, ("2", "26"), "{0} à {1} pour 0,3"))
      for pi in CIBLES),
    *(Lien(_I1, _E2, {"pi": 0.02}, rf"f = {f} : .* sur les pas 0 à 11 = {NOMBRE}", (v,),
           _seules("tab:criteres-j3"))
      for f, v in ((r"1\.05", "0,966151"), (r"1\.10", "0,982287"), (r"1\.15", "0,998406"))),
    # Alternance (I1-e3) : verdict de la calibration et variantes de vitesse
    Lien(_I1, _E3, {"pi": 0.02}, r"calibration : premier terme négatif de b_t au pas (\d+)", ("7",),
         (("tab:criteres-j3", ("négative à partir du pas {0}",)),)),
    *(Lien(_I1, _E3, {"pi": 0.02}, rf"^\s*{nom} : changements de signe \(a\) 0, \(b\) (\d+) ", (v,),
           (("tab:criteres-j3", (phrase,)),))
      for nom, v, phrase in ((r"λ_v × 2", "4", "{0} sous \\lambda_v"),
                             (r"λ_IN × 2", "2", "{0} sous \\lambda_{{\\mathit{{IN}}}}"),
                             (r"λ_v et λ_IN × 2", "6", "{0} sous les deux ensemble"),
                             (r"ψ_ξ × 2", "1", "{0} sous \\psi_\\xi"))),
    # Persistance (I1-e4)
    *(Lien(_I1, _E4, {"pi": 0.02, "choc": choc}, rf"de \|e_t\|/pic : {NOMBRE}", (v,),
           _seules("sec:menages-conditions", "tab:criteres-j3"))
      for choc, v in (("G", "0,172"), ("Tr", "0,205"))),
    # Bloc ménages : propension, canaux du budget, vitesses, dépôts
    Lien(_MENAGES, _CANAUX, {}, rf"à l'impact : {NOMBRE} \(θ_H = 0,8\) ; {NOMBRE} \(θ_H = 1\)",
         ("0,4487", "0,5609"), _seules("sec:production-conditions", "sec:menages-conditions")),
    Lien(_MENAGES, _CANAUX, {}, rf"à long terme, i_D = 3 % : {NOMBRE} \(θ_H = 0,8\) ; {NOMBRE} ",
         ("0,7914", "0,9892"), _seules("sec:production-conditions", "sec:menages-conditions")),
    Lien(_MENAGES, _CANAUX, {}, rf"à long terme, i_D = 0 : {NOMBRE} \(θ_H = 0,8\) ; {NOMBRE} ",
         ("0,7658", "0,9573"), _seules("sec:menages-conditions")),
    Lien(_MENAGES, _CANAUX, {}, rf"revenu disponible {NOMBRE} % ; budget {NOMBRE} %",
         ("1,077", "0,664"), _seules("sec:menages-conditions")),
    Lien(_MENAGES, _CANAUX, {}, rf"glissement \+ 1 point, .* réduit de {NOMBRE} % du revenu", ("1,04",),
         (("sec:menages-inflation", ("environ {0} % du revenu disponible du mois",)),)),
    Lien(_MENAGES, _CANAUX, {}, rf"cible − 1 point : budget {NOMBRE} %", ("0,575",),
         _seules("tab:menages-restitution", "sec:investissement-conditions")),
    Lien(_MENAGES, "test_vitesses_publication_du_verdict_relatif", {},
         rf"π\* = 2%, 720 pas : .*tours\) {NOMBRE} rel\..* {NOMBRE} abs\. \(critère",
         ("6,4", "2,7"), (("sec:menages-conditions", ("{0} \\cdot 10^{{-8}}", "{1} \\cdot 10^{{-9}}")),),
         (1e8, 1e9)),
    Lien(_J3D1, "test_bornes_d_de_la_fiche_5_en_o2", {"pi": 0.0},
         rf"G\^plan × 1,05 .* de D_H/D_H d'ouverture = {NOMBRE} ", ("0,998044",),
         _seules("sec:menages-conditions")),
    *(Lien(_J3D1, "test_arret_de_x4_seule_en_o2_fait_du_banc", {},
           rf"π\* = {pi} %, G\^plan × 1,05 .* : arrêt au pas (\d+) :", (v,),
           (("sec:menages-conditions", (phrase,)),))
      for pi, v, phrase in ((0, "3", "au pas {0} à \\pi^\\ast = 0"), (2, "4", "au pas {0} à 2 %"),
                            (10, "10", "au pas {0} à 10 %"))),
    # Bloc investissement
    Lien(_INVEST, "test_refus_de_credit", {},
         rf"plan d'investissement .* : {NOMBRE} % au pas (\d+) ; .* : {NOMBRE} % au pas (\d+)",
         ("0,63", "15", "0,19", "27"), (("sec:investissement-financement", (
             "+{0} % sur les 12 pas qui suivent la levée (pas 12 à 23, au pas {1})",
             "{2} % en valeur absolue sur les pas 24 à 39 (au pas {3})")),)),
    Lien(_INVEST, "test_formes_fermees_sous_un_ecart_de_taux_permanent", {},
         rf"λ_ti × 1\.0 : .* contre {NOMBRE} \(.* contre {NOMBRE} \(",
         ("0,8666296541", "1,8462326928"), _seules("sec:investissement-conditions")),
    Lien(_INVEST, "test_hors_cible_durable", {}, rf"tu {NOMBRE} contre .* ; x {NOMBRE} contre",
         ("1,5076949162", "1,0612226538"), _seules("sec:investissement-conditions")),
    Lien(_INVEST, "test_vitesses_de_la_fiche_6", {}, rf"6480 pas : K/Y \(ii\) {NOMBRE} ;", ("5,1",),
         (("sec:investissement-conditions", ("{0} \\cdot 10^{{-8}}",)),), 1e8),
    Lien(_INVEST, "test_vitesses_de_la_fiche_6", {}, rf"2160 pas : .* tu {NOMBRE} ;", ("4,2",),
         (("sec:investissement-conditions", ("{0} \\cdot 10^{{-6}}",)),), 1e6),
    Lien(_INVEST, "test_seuils_d1_et_d2_en_equilibre_partiel", {}, rf"rapport = {NOMBRE}$",
         ("1,507",), (("sec:investissement-conditions",
                       ("rapport du tour 120 au tour 12 de {0}",)),)),
    Lien(_J3D1, "test_bornes_c_de_la_fiche_6_signe_et_delai", {"pi": 0.02},
         rf"min_t \(I\^plan/I\^plan_c − 1\) = -{NOMBRE}", ("2,0",),
         (("sec:investissement-conditions", ("ne baisse que de {0} % au plus",)),), 100.0),
    Lien(_INVEST, "test_refus_de_credit", {},
         rf"pas 12 : .* ΔDiv_F/ΔL_base = {NOMBRE}% ; .* = {NOMBRE}%", ("96,0", "80,3"),
         _seules("sec:banque-offre")),
    Lien(_INVEST, "test_refus_de_credit", {}, rf"creux de ΔDiv_F/ΔL_base au pas (\d+) \({NOMBRE}%\)",
         ("16", "-8,2"), (("sec:banque-offre", ("{1} % (pas {0})",)),)),
    # Blocs banque, et banque centrale et anticipations
    Lien("test_banque.py", "test_bornes_plancher_inactif_publie", {"scenario": "taux nul"},
         rf"Div/Π au plus bas {NOMBRE} au pas 1 ", ("0,7240",), _seules("sec:banque-conditions")),
    Lien("test_banque.py", "test_bornes_plancher_inactif_publie", {"scenario": "taux + 5 points"},
         rf"Div/Π au plus bas {NOMBRE} au pas 13 ", ("0,6660",), _seules("sec:banque-conditions")),
    Lien("test_banque_centrale.py", "test_bornes_depense_reduite_prescription_exacte", {"pi": 0.0},
         rf"taux directeur minimal {NOMBRE} %", ("0,503917",),
         _seules("sec:banque_centrale-conditions")),
    Lien(_BOUCLE, "test_v5_moyennes_des_pas_660_a_719_dans_les_bandes", {"pi": 0.02},
         rf"π\^e_0 \+ 1 point : .* B8 -{NOMBRE} ;", ("2,65",),
         (("sec:banque_centrale-conditions", ("{0} \\cdot 10^{{-5}} point",)),), 1e5),
    Lien(_BOUCLE, "test_v5_moyennes_des_pas_660_a_719_dans_les_bandes", {"pi": 0.0},
         rf"π\^e_0 \+ 1 point : .* B3 {NOMBRE} ;", ("1,80",),
         (("sec:banque_centrale-conditions", ("{0} \\cdot 10^{{-6}} point",)),), 1e6),
    Lien(_BOUCLE, _ARRIVEE, {"pi": 0.0}, rf"λ_e = 0\.4, π\^e_0 \+ 1 point : .* W {NOMBRE} ;", ("2,3",),
         (("sec:banque_centrale-conditions",
           ("d'au plus {0} \\cdot 10^{{-11}} (à \\lambda_e = 0,4)",)),), 1e11),
    Lien(_BOUCLE, "test_v6_decroissance_des_ecarts_au_controle", {"pi": 0.02},
         rf"π\^e_0 \+ 1 point : .* x4 \(ln p\) {NOMBRE}", ("4,28",),
         (("sec:banque_centrale-conditions", ("{0} \\cdot 10^{{-4}}",)),), 1e4),
    # Finances publiques : plafond de E1 et rationnement par E6 (#154)
    *(Lien(_BORNES, _T154, {"theta_Tr": theta, "part": 1.0, "pi": pi},
           r"part plafonnée maximale 1\.0+e\+00 \(pas (\d+)\)", (v,), (
               ("sec:finances_publiques-depense", (phrase,)), (_S, (phrase,))))
      for valeurs in (("6", "10"),) for phrase in ("à l'un des pas {} à {} selon".format(*valeurs),)
      for theta, pi, v in ((0.3, 0.0, valeurs[0]), (0.2, 0.10, valeurs[1]))),
    Lien(_BORNES, _T154, {"theta_Tr": 0.2, "part": 1.0, "pi": 0.0},
         rf"part non versée maximale {NOMBRE} \(pas 12\)", ("0,0173",),
         _seules("sec:finances_publiques-transferts", _S)),
    Lien(_BORNES, _T154, {"theta_Tr": 0.3, "part": 1.0, "pi": 0.10},
         rf"part non versée maximale {NOMBRE} \(pas 12\)", ("0,6212",),
         _seules("sec:finances_publiques-transferts", _S)),
    Lien(_BORNES, _T154, {"theta_Tr": 0.1, "part": 1.0, "pi": 0.10},
         rf"min_t \(y/y\^c − 1\) = {NOMBRE} ", ("-24,0",), _seules(_S), 100.0),
    Lien(_BORNES, _T154, {"theta_Tr": 0.2, "part": 1.0, "pi": 0.10},
         rf"min_t \(y/y\^c − 1\) = {NOMBRE} ", ("-25,5",), _seules(_S), 100.0),
    *(Lien(_BORNES, _T154, {"theta_Tr": theta, "part": 1.0, "pi": pi},
           rf"part plafonnée maximale {NOMBRE} \(pas 12\)", (v,),
           (("sec:finances_publiques-depense", (phrase.format(*valeurs),)),))
      for theta, valeurs, phrase in (
          (0.0, ("0,023", "0,080", "0,393"),
           "atteint au plus {}, {} et {} à \\theta_{{{{\\mathit{{{{Tr}}}}}}}} = 0"),
          (0.1, ("0,517", "0,575", "0,912"), "{}, {} et {} à \\theta_{{{{\\mathit{{{{Tr}}}}}}}} = 0,1"))
      for pi, v in zip(CIBLES, valeurs)),
    # Cliquet à ν_G = 1
    Lien(_COMPLET, _CLIQUET, {}, rf"part plafonnée maximale {NOMBRE} au pas 12", ("0,048027",),
         _seules("sec:finances_publiques-depense")),
    *(Lien(_COMPLET, _CLIQUET, {},
           rf"pas actif {t} : croissance de G\^visé {NOMBRE} ; .* − 1 {NOMBRE}$", (croissance, marge),
           (("sec:finances_publiques-depense", (_suite(_CROISSANCES), _suite(_MARGES))),), 1e3)
      for t, croissance, marge in zip(range(15, 21), _CROISSANCES, _MARGES, strict=True)),
    Lien(_COMPLET, _CLIQUET, {}, r"actif aux pas \[(\d+), (\d+), 16, 17, 18, 19, (\d+)\]",
         ("12", "15", "20"), (("sec:finances_publiques-depense", ("pas {0} et {1} à {2}",)),
                              ("sec:ecartees", ("pas {0} et {1} à {2}",)))),
    Lien(_COMPLET, _CLIQUET, {}, rf"\(b\) choc : .* minimal {NOMBRE} au pas (\d+)", ("8,026", "16"),
         (("sec:finances_publiques-depense", ("+{0} \\cdot 10^{{-6}} sous le choc, au pas {1}",)),),
         (1e6, 1.0)),
    # Placement raté de moitié, caisse au retour
    *_aux_trois_cibles(_COMPLET, _PLACEMENT, rf"M\^G/M\^G\* = {NOMBRE}$",
                       ("0,991241", "0,972049", "0,891505"), _seules(_S)),
    *(Lien(_COMPLET, _CAISSE, {"pi": pi}, motif, (v,), ((_S, (phrase.format(*valeurs),)),))
      for motif, valeurs, phrase in (
          (rf"n_a = 12 \(appel direct.* h_ret = {NOMBRE} %", ("10,25", "14,79", "44,07"),
           "{}, {} et {} % à n_a = 12"),
          (rf"n_a = 52 \(appel direct.* h_ret = {NOMBRE} %", ("10,30", "14,81", "43,92"),
           "{}, {} et {} % à n_a = 52"),
          (rf"forme statique − moteur, n_a = 12 : {NOMBRE} point", ("0,8", "1,4", "2,6"),
           "surestime le moteur de {}, {} et {} points"))
      for pi, v in zip(CIBLES, valeurs)),
    *(Lien(_COMPLET, "test_caisse_sur_le_moteur", {"pi": pi},
           rf"−5 % .* taux directeur : .* au plus bas {NOMBRE} % au tour (\d+)", (v, "15"),
           ((_S, ("minimum {} et {} %, au tour {{1}}".format(*valeurs),)),))
      for valeurs in (("2,00", "10,01"),) for pi, v in zip(CIBLES[1:], valeurs, strict=True)),
    *_aux_trois_cibles(_COMPLET, _CAISSE, rf"moteur : .* − 1 = {NOMBRE} %", ("9,48", "13,35", "41,44"),
                       _seules(_S)),
    Lien(_COMPLET, "test_caisse_sur_le_moteur", {"pi": 0.0},
         rf"−5 % .* taux directeur : {NOMBRE} % au tour 12, au plus bas {NOMBRE} % au tour (\d+)",
         ("0,23", "0,0066", "15"),
         ((_S, ("{0} % par an au tour 12", "{1} % au plus bas, au tour {2}")),)),
    # Retour après un compte du Trésor vidé (C219)
    *(Lien(_BORNES, _T219, {"scenario": scenario, "pi": pi, "nu_G": 1.15},
           r"max\(0 ; i_CB B/n_a\) (\d+) pas", (v,),
           ((_S, ("{}, {} et {} sous ({})".format(*valeurs, scenario.split()[0]),)),))
      for scenario, valeurs in (("T1 (θ_Tr = 0,3, ς_B = 0,95)", ("16", "10", "0")),
                                ("T1' (θ_Tr = 0,1, ς_B = 1)", ("16", "10", "3")),
                                ("T2 (θ_G × 0,5)", ("110", "19", "2")))
      for pi, v in zip(CIBLES, valeurs)),
    Lien(_BORNES, _T219_VI, {"pi": 0.0}, r"pas où i_CB < 0 : (\d+) à (\d+), (\d+) à (\d+) \((\d+) pas\)",
         ("4", "27", "34", "235", "226"), ((_S, ("aux pas {0} à {1} et {2} à {3} ({4} pas",)),)),
    Lien(_BORNES, _T219_VI, {"pi": 0.02}, r"pas où i_CB < 0 : (\d+) à (\d+) \(", ("6", "24"),
         ((_S, ("aux pas {0} à {1} à 2 %",)),)),
    Lien(_BORNES, _T219_VI, {"pi": 0.10}, r"pas où i_CB < 0 : (\d+) à (\d+) \(2 pas\)", ("14", "15"),
         ((_S, ("aux pas {0} et {1} à 10 %",)),)),
    *_aux_trois_cibles(_BORNES, _T219_VI, rf"min i_CB {NOMBRE}%", ("-9,43", "-7,67", "-0,285"),
                       _seules(_S)),
    # Pays joué sous φ = 0
    Lien(_COMPLET, "test_temps_de_doublement_sous_phi_nul", {"pi": 0.10},
         r"pas t = (\d+), tour (\d+) ", ("220", "221"),
         ((_S, ("au pas {0}, soit le tour {1}",)),)),
    Lien(_COMPLET, "test_temps_de_doublement_sous_phi_nul", {"pi": 0.10}, r"^\s*arrêt au pas (\d+) :",
         ("575",), (("tab:chantiers", ("au pas {0}",)),)),
    Lien(_COMPLET, "test_temps_de_doublement_en_regime_lineaire", {"pi": 0.10},
         r"^\s*arrêt au pas (\d+) :", ("1 501",), (("tab:chantiers", ("au pas {0}",)),)),
)


def mesures(lien, lignes):
    """Valeurs publiées du lien, mises à l'échelle du littéral ; `ValueError` si son motif ne se lit
    pas dans exactement une ligne de `lignes`."""
    lues = [m.groups() for ligne in lignes if (m := re.search(lien.motif, ligne))]
    if len(lues) != 1 or len(lues[0]) != len(lien.valeurs):
        raise ValueError(f"motif {lien.motif!r} lu dans {len(lues)} lignes publiées, une attendue")
    echelles = lien.echelle if isinstance(lien.echelle, tuple) else (lien.echelle,) * len(lien.valeurs)
    return [float(x) * e for x, e in zip(lues[0], echelles, strict=True)]


def ecarts(lien, lignes, comparer):
    """Défauts du lien sur les lignes publiées par son test : liste de textes, vide si chaque mesure
    égale son littéral à l'arrondi publié (`comparer` d'`outils/etat_stationnaire.py`)."""
    try:
        lues = mesures(lien, lignes)
    except ValueError as defaut:
        return [str(defaut)]
    return [f"mesuré {x:.12g}, publié {v} ({', '.join(s for s, _ in lien.textes)})"
            for v, x in zip(lien.valeurs, lues, strict=True) if not comparer(v.replace(" ", ""), x)[2]]


def cle(lien, liens=LIENS):
    """(test, cas, rang) du lien : rang parmi les liens du même test et du même cas, dans l'ordre du registre."""
    memes = [x for x in liens if (x.fichier, x.fonction, x.cas) == (lien.fichier, lien.fonction, lien.cas)]
    return lien.fonction, " ; ".join(f"{k} = {v}" for k, v in lien.cas.items()), next(
        i for i, x in enumerate(memes) if x is lien)


# Liens en attente de republication (#340, décision M54 : épargne des ménages sensible au taux) → valeurs mesurées, dans
# l'ordre et à la précision de celles du lien.
A_REPUBLIER: dict[tuple[str, str, int], tuple[str, ...]] = {
    (_T87, "scenario = θ_G × 0,95 (demande autonome −5 %) ; pi = 0.0", 0): ("0,025256",),
    (_T87, "scenario = θ_G × 0,95 (demande autonome −5 %) ; pi = 0.02", 0): ("0,031709",),
    (_T87, "scenario = θ_G × 0,95 (demande autonome −5 %) ; pi = 0.1", 0): ("0,053371",),
    (_E2, "pi = 0.02", 0): ("4", "10"),
    (_T154, "theta_Tr = 0.1 ; part = 1.0 ; pi = 0.0", 0): ("4", "14"),
    (_T154, "theta_Tr = 0.1 ; part = 1.0 ; pi = 0.02", 0): ("4", "14"),
    (_T154, "theta_Tr = 0.1 ; part = 1.0 ; pi = 0.1", 0): ("4", "14"),
    (_T154, "theta_Tr = 0.2 ; part = 1.0 ; pi = 0.0", 0): ("3", "16"),
    (_T154, "theta_Tr = 0.2 ; part = 1.0 ; pi = 0.02", 0): ("3", "16"),
    (_T154, "theta_Tr = 0.2 ; part = 1.0 ; pi = 0.1", 0): ("3", "16"),
    (_T154, "theta_Tr = 0.3 ; part = 1.0 ; pi = 0.0", 0): ("2", "17"),
    (_T154, "theta_Tr = 0.3 ; part = 1.0 ; pi = 0.02", 0): ("2", "17"),
    (_T154, "theta_Tr = 0.3 ; part = 1.0 ; pi = 0.1", 0): ("2", "17"),
    (_E2, "pi = 0.02", 1): ("0,965188",),
    (_E2, "pi = 0.02", 2): ("0,980369",),
    (_E2, "pi = 0.02", 3): ("0,995542",),
    (_E3, "pi = 0.02", 0): ("6",),
    (_E3, "pi = 0.02", 1): ("1",),
    (_E3, "pi = 0.02", 2): ("1",),
    (_E3, "pi = 0.02", 3): ("1",),
    (_E4, "pi = 0.02 ; choc = G", 0): ("0,153",),
    (_E4, "pi = 0.02 ; choc = Tr", 0): ("0,184",),
    ("test_bornes_d_de_la_fiche_5_en_o2", "pi = 0.0", 0): ("0,998149",),
    ("test_refus_de_credit", "", 0): ("0,74", "15", "0,37", "27"),
    ("test_bornes_c_de_la_fiche_6_signe_et_delai", "pi = 0.02", 0): ("1,9",),
    ("test_refus_de_credit", "", 1): ("96,9", "81,3"),
    ("test_refus_de_credit", "", 2): ("17", "-8,0"),
    (_T154, "theta_Tr = 0.2 ; part = 1.0 ; pi = 0.1", 1): ("9",),
    (_T154, "theta_Tr = 0.1 ; part = 1.0 ; pi = 0.1", 1): ("-22,4",),
    (_T154, "theta_Tr = 0.2 ; part = 1.0 ; pi = 0.1", 2): ("-24,0",),
    (_CLIQUET, "", 0): ("0,047882",),
    (_CLIQUET, "", 1): ("1,647", "1,263"),
    (_CLIQUET, "", 2): ("2,246", "1,459"),
    (_CLIQUET, "", 3): ("2,641", "2,120"),
    (_CLIQUET, "", 8): ("1263,000", "14"),
    (_CAISSE, "pi = 0.1", 2): ("2,5",),
    ("test_caisse_sur_le_moteur", "pi = 0.02", 0): ("2,15", "15"),
    ("test_caisse_sur_le_moteur", "pi = 0.1", 0): ("10,17", "15"),
    (_CAISSE, "pi = 0.0", 3): ("9,50",),
    (_CAISSE, "pi = 0.02", 3): ("13,41",),
    (_CAISSE, "pi = 0.1", 3): ("41,54",),
    ("test_caisse_sur_le_moteur", "pi = 0.0", 0): ("0,29", "0,1537", "15"),
    (_T219, "scenario = T1 (θ_Tr = 0,3, ς_B = 0,95) ; pi = 0.0 ; nu_G = 1.15", 0): ("14",),
    (_T219, "scenario = T1 (θ_Tr = 0,3, ς_B = 0,95) ; pi = 0.02 ; nu_G = 1.15", 0): ("8",),
    (_T219, "scenario = T1' (θ_Tr = 0,1, ς_B = 1) ; pi = 0.0 ; nu_G = 1.15", 0): ("13",),
    (_T219, "scenario = T1' (θ_Tr = 0,1, ς_B = 1) ; pi = 0.02 ; nu_G = 1.15", 0): ("7",),
    (_T219, "scenario = T1' (θ_Tr = 0,1, ς_B = 1) ; pi = 0.1 ; nu_G = 1.15", 0): ("0",),
    (_T219, "scenario = T2 (θ_G × 0,5) ; pi = 0.0 ; nu_G = 1.15", 0): ("94",),
    (_T219, "scenario = T2 (θ_G × 0,5) ; pi = 0.02 ; nu_G = 1.15", 0): ("14",),
    (_T219, "scenario = T2 (θ_G × 0,5) ; pi = 0.1 ; nu_G = 1.15", 0): ("0",),
    (_T219_VI, "pi = 0.02", 0): ("6", "19"),
    (_T219_VI, "pi = 0.0", 1): ("-7,59",),
    (_T219_VI, "pi = 0.02", 1): ("-5,78",),
    (_T219_VI, "pi = 0.1", 1): ("1,708",),
    ("test_temps_de_doublement_sous_phi_nul", "pi = 0.1", 0): ("460", "461"),
    ("test_temps_de_doublement_en_regime_lineaire", "pi = 0.1", 0): ("2616",),
}


class MotifPerime(NamedTuple):
    """Lien dont la mesure ne s'écrit plus sous la forme que lit son motif : la phrase du texte est à récrire, non la
    seule valeur. `motif`, `valeurs`, `echelle` : la ligne publiée aujourd'hui et ce qu'on y lit ; `raison` : ce qui
    a changé."""

    motif: str
    valeurs: tuple[str, ...]
    raison: str
    echelle: float = 1.0


_PLAFONNEE = rf"part plafonnée maximale {NOMBRE} \(pas (\d+)\)"
_NON_VERSEE = rf"part non versée maximale {NOMBRE} \(pas (\d+)\)"
_PAS_DU_CLIQUET = (r"actif aux pas \[(\d+), (\d+), (\d+), (\d+)\]", ("12", "15", "16", "17"))
_MAXIMUM_DEPLACE = "le maximum n'est plus au pas 12, dernier du placement raté"
_PAS_NON_ACTIF = "le plafond de E1 ne mord plus après le pas 17 : quatre pas actifs au lieu de sept"
MOTIFS_PERIMES: dict[tuple[str, str, int], MotifPerime] = {
    (_T154, "theta_Tr = 0.0 ; part = 1.0 ; pi = 0.02", 0): MotifPerime(_PLAFONNEE, ("0,079", "9"), _MAXIMUM_DEPLACE),
    (_T154, "theta_Tr = 0.0 ; part = 1.0 ; pi = 0.1", 0): MotifPerime(_PLAFONNEE, ("0,379", "9"), _MAXIMUM_DEPLACE),
    (_T154, "theta_Tr = 0.1 ; part = 1.0 ; pi = 0.0", 1): MotifPerime(_PLAFONNEE, ("0,514", "7"), _MAXIMUM_DEPLACE),
    (_T154, "theta_Tr = 0.1 ; part = 1.0 ; pi = 0.02", 1): MotifPerime(_PLAFONNEE, ("0,569", "7"), _MAXIMUM_DEPLACE),
    (_T154, "theta_Tr = 0.1 ; part = 1.0 ; pi = 0.1", 2): MotifPerime(_PLAFONNEE, ("0,883", "9"), _MAXIMUM_DEPLACE),
    (_T154, "theta_Tr = 0.2 ; part = 1.0 ; pi = 0.0", 1): MotifPerime(_NON_VERSEE, ("0,0115", "5"), _MAXIMUM_DEPLACE),
    (_T154, "theta_Tr = 0.3 ; part = 1.0 ; pi = 0.1", 1): MotifPerime(_NON_VERSEE, ("0,5912", "7"), _MAXIMUM_DEPLACE),
    (_CLIQUET, "", 4): MotifPerime(*_PAS_DU_CLIQUET, _PAS_NON_ACTIF),
    (_CLIQUET, "", 5): MotifPerime(*_PAS_DU_CLIQUET, _PAS_NON_ACTIF),
    (_CLIQUET, "", 6): MotifPerime(*_PAS_DU_CLIQUET, _PAS_NON_ACTIF),
    (_CLIQUET, "", 7): MotifPerime(*_PAS_DU_CLIQUET, _PAS_NON_ACTIF),
    (_T219_VI, "pi = 0.0", 0): MotifPerime(
        r"pas où i_CB < 0 : (\d+) à (\d+), (\d+) à (\d+), (\d+) à (\d+) \((\d+) pas\)",
        ("4", "21", "35", "45", "55", "187", "162"), "trois intervalles de taux négatif au lieu de deux"),
    (_T219_VI, "pi = 0.1", 0): MotifPerime(r"pas où i_CB < 0 : aucun$", (), "le taux directeur reste positif"),
    ("test_temps_de_doublement_sous_phi_nul", "pi = 0.1", 1): MotifPerime(
        r"^\s*aucun arrêt sur (\d+) pas", ("720",), "la trajectoire va au bout des 720 pas, sans arrêt"),
}


def defauts(lien, lignes, comparer, attendus=A_REPUBLIER, perimes=MOTIFS_PERIMES, liens=LIENS):
    """`ecarts` du lien. En attente de republication, l'écart au littéral est attendu, strictement, et la mesure doit
    être celle que nomme le registre : une ligne absente, une autre mesure ou un retour au littéral est un défaut. Pour
    un motif périmé, le motif du lien ne doit lire aucune ligne, et celui de remplacement la mesure nommée."""
    ici = cle(lien, liens)
    if ici in perimes:
        perime = perimes[ici]
        if any(re.search(lien.motif, ligne) for ligne in lignes):
            return [f"{ici} : motif lu de nouveau, marque de `MOTIFS_PERIMES` à retirer"]
        lien = lien._replace(motif=perime.motif, valeurs=perime.valeurs, echelle=perime.echelle)
        return [f"{ici}, motif périmé : {d}" for d in ecarts(lien, lignes, comparer)]
    if ici not in attendus:
        return ecarts(lien, lignes, comparer)
    autres = ecarts(lien._replace(valeurs=attendus[ici]), lignes, comparer)
    if autres:
        return [f"{ici}, en attente de republication, autre mesure que celle du registre : {d}" for d in autres]
    return [] if ecarts(lien, lignes, comparer) else [f"{ici} : reproduit, marque de `A_REPUBLIER` à retirer"]


def designe(lien, fichier, fonction, parametres):
    """Vrai si le lien désigne ce cas de test."""
    return (lien.fichier, lien.fonction) == (fichier, fonction) and all(
        nom in parametres and parametres[nom] == valeur for nom, valeur in lien.cas.items())


def defauts_de_collecte(liens, cas):
    """Liens des fichiers collectés qui ne désignent pas exactement un cas, ou dont le cas ne demande
    pas `publier` ou est marqué en échec attendu : liste de textes, vide si tout est en ordre."""
    fichiers = {c.fichier for c in cas}
    rendus = []
    for lien in liens:
        if lien.fichier not in fichiers:
            continue
        nom = f"{lien.fichier}::{lien.fonction} {lien.cas}"
        designes = [c for c in cas if designe(lien, c.fichier, c.fonction, c.parametres)]
        if len(designes) != 1:
            rendus.append(f"{nom} : {len(designes)} cas de test, un attendu")
        elif not designes[0].publie:
            rendus.append(f"{nom} : ne demande pas la fixture `publier`")
        elif designes[0].echec_attendu:
            rendus.append(f"{nom} : marqué en échec attendu, l'écart serait masqué")
    return rendus
