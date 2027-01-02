"""Formes fermées de l'état stationnaire jusqu'à la dette consolidée : module feuille de `moteur/`.

Contrat : ADR 0014, annotation du 01/01/2027 (Dette-2), points 1 et 2 ; ADR 0015, annotation du
même jour, point 1. Étapes 1 à 5 de l'ordre triangulaire des sections `sec:<bloc>-stationnaire` :
cadre et taux, offre, financement des entreprises, banque, richesse des ménages (forme fermée
linéaire) et dette consolidée. La suite (rappel de dette, impôt, fermeture, dette brute) est dans
`nations.scenarios.stationnaire`, qui importe ce module et en réexporte les noms : chaque étape a
une seule maison, et `moteur/` n'importe pas `scenarios/`.

**Dette visée** (même annotation de l'ADR 0014, points 3 et 4 ; M53, P756, P757). `dette_visee` rend
b̄, dette consolidée de l'état stationnaire sans rappel aux leviers de référence, en années de
production potentielle. Seule écriture de la formule : la phase 0 du moteur l'appelle à chaque pas
sur π*_t, l'état initial et le script sur leurs entrées.

**Origine.** Fonctions venues de `nations.scenarios.stationnaire` ; `formes_sans_rappel` est le
début du corps d'`etat_stationnaire`. Ordre des opérations conservé : mêmes opérandes, mêmes
parenthèses, mêmes appels (`**`, `math.exp`), aucune simplification algébrique.

**Module feuille** : bibliothèque standard seule ; fonctions pures sur des flottants, sans table,
cache, graine ni argument optionnel ; aucune boucle, aucun point fixe.

**Concordance** : ces formes n'ont ni label ni balise (P252) ; chaque étape renvoie à sa section
par un commentaire `# sec:<bloc>-stationnaire`. Seule `dette_visee`, règle que le moteur exécute à
chaque pas, porte une balise.

**Conversions** : formes écrites à n_a quelconque (le script d'état stationnaire les évalue à
n_a ∈ {4 ; 12 ; 52}). `facteurs`, `rho_IN`, `rho_K`, `formes_sans_rappel` et `dette_visee` sont des
exemptions fermées et nommées du test « conversion unique » (ADR 0015, point 13).

Unités : u.m. (unité monétaire), u.v. (unité de volume), personnes ; « par pas » pour un flux,
« d'ouverture » pour un stock ; taux annuels en fraction par an.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import NamedTuple


@dataclass(frozen=True)
class EntreesStationnaires:
    """Entrées du résolveur, sous les noms des tables du moteur (ADR 0015, point 7).

    Champs obligatoires, sans valeur par défaut : le type ne porte aucune valeur de référence
    (celles du moteur restent dans les tables, celles du script dans ses `Parametres`). Aucune
    vitesse, aucun gain hors φ_b, aucune entrée de scénario n'y figure : une vitesse d'ajustement ne
    détermine pas l'état d'arrivée ; φ_b, gain du rappel de dette, le déplace (M53). ζ, η_r et η_D sont des sensibilités de niveau, sans effet quand
    le taux réel qu'elles lisent est à sa norme. Les entrées de scénario ς_L et ς_B n'y figurent pas : ς_L = ς_B = 0 est une
    hypothèse structurelle des formes (placement réussi). Le domaine est plus large que celui des tables (n_a ≠ 12, ν_G = 1) : seul n_a, entier
    ≥ 1, est contrôlé ici ; les domaines de définition restent ceux des tables (moteur) et de
    `controler_domaine` (script).
    """

    pas_par_an: int  # n_a, pas par an
    g_pr: float  # croissance de la productivité, par an
    sigma: float  # σ, durée de stock visée, années de ventes
    kappa: float  # κ, coefficient de capital, années
    g_N: float  # croissance de la population active, par an
    U_eq: float  # U^eq, chômage d'équilibre, fraction de la population active
    mu_bar: float  # μ̄, marge visée, fraction du coût unitaire
    nu_H: float  # ν_H, richesse visée, années de revenu de Haig-Simons
    eta_D: float  # η_D, sensibilité de l'épargne, par unité de taux réel annuel
    delta: float  # δ, dépréciation, par an
    tu_bar: float  # t̄u, utilisation normale, fraction de la capacité normale
    lv_etoile: float  # lv*, levier visé, fraction du capital comptable
    nu_F: float  # ν_F, dépôts visés des entreprises, années de ventes
    zeta: float  # ζ, élasticité de l'utilisation visée, par unité de taux réel annuel
    eta_r: float  # η_r, élasticité de l'investissement, par unité de taux réel annuel
    varpi_L: float  # ϖ_L, écart du taux des crédits, par an
    varpi_D: float  # ϖ_D, écart du taux des dépôts, par an
    vartheta: float  # ϑ, fonds propres visés, fraction des crédits
    pi_etoile: float  # π*, cible d'inflation, par an (π̄ = π*)
    r_bar: float  # r̄, taux réel de Fisher sur la cible (taux de référence de E4), par an
    theta_CB: float  # θ_CB, part du besoin d'émission achetée par la banque centrale
    tau_H: float  # τ_H, taux de l'impôt des ménages, fraction de l'assiette
    tau_F: float  # τ_F, taux de l'impôt des entreprises, fraction de l'assiette
    theta_Tr: float  # θ_Tr, transferts, fraction de la production potentielle
    phi: float  # φ, couverture des intérêts, sans dimension, {0 ; 1}
    phi_b: float  # φ_b, rappel de dette, par an ; lu par la seule `etat_stationnaire` du résolveur
    nu_G: float  # ν_G, compte du Trésor visé, multiple des paiements dus d'un pas (E8, M36)
    p_0: float  # normalisation du prix, u.m. par u.v.
    pr_0: float  # normalisation de la productivité, u.v. par personne et par pas
    N_pa_0: float  # population active, personnes

    def __post_init__(self) -> None:
        n = self.pas_par_an
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError(f"pas_par_an = {n!r} : entier ≥ 1 attendu (formes définies à n_a ≥ 1)")


class Facteurs(NamedTuple):
    """Facteurs du cadre (`sec:cadre-calendrier`), sans dimension."""

    g: float  # croissance réelle annuelle (1 + g_pr)(1 + g_N) − 1, par an
    Gr: float  # G_r, facteur réel par pas
    Pp: float  # Π_p, facteur des prix par pas
    Gam: float  # Γ̄, facteur nominal par pas
    gam: float  # γ̄ = Γ̄ − 1, par pas
    pis: float  # π^pas = Π_p − 1, par pas


class Taux(NamedTuple):
    """Taux de l'état stationnaire (BC1 au point fixe, B1, B2, E4, S1, taux réel des dépôts),
    fractions par an."""

    i_CB: float  # taux directeur
    i_ref: float  # taux de référence de E4 (lecture A : paramètre r̄)
    i_L: float  # taux des crédits
    i_D: float  # taux des dépôts
    rho_L: float  # ϱ_L, taux réel des crédits
    rho_D: float  # ϱ_D, taux réel des dépôts


class FormesSansRappel(NamedTuple):
    """Grandeurs des étapes 1 à 5, dans l'ordre de calcul, pour la suite de la résolution.

    Flux en u.m. par pas, stocks en u.m. d'ouverture, volumes en u.v., sauf indication.
    """

    facteurs: Facteurs  # facteurs du cadre
    taux: Taux  # taux de l'état
    d_rho: float  # Δϱ = ϱ_L − ϱ̄_L, par an
    p: float  # prix, u.m. par u.v.
    N_pa: float  # population active, personnes
    N: float  # emploi, personnes
    pr: float  # productivité, u.v. par personne et par pas
    y: float  # production, u.v. par pas
    y_pot: float  # production potentielle, u.v. par pas
    y_sur_v: float  # production sur ventes, sans dimension
    v: float  # ventes, u.v. par pas
    UC: float  # coût unitaire, u.m. par u.v.
    W: float  # salaire, u.m. par personne et par pas
    WB: float  # masse salariale, u.m. par pas
    IN_vol: float  # stocks en volume, u.v. d'ouverture
    rho_IN: float  # ϱ̄_IN, valeur comptable des stocks sur le coût du pas, sans dimension
    IN: float  # stocks, u.m. d'ouverture
    dIN: float  # variation des stocks, u.m. par pas
    tu: float  # utilisation, fraction de la capacité normale
    K_vol: float  # capital en volume, u.v. d'ouverture
    rho_K: float  # ϱ̄_K, valeur comptable du capital sur le prix courant, sans dimension
    K: float  # capital, u.m. d'ouverture
    I_vol: float  # investissement en volume, u.v. par pas
    I: float  # investissement, u.m. par pas
    ti: float  # taux d'investissement, sans dimension
    PIB: float  # u.m. par pas
    L: float  # crédits, u.m. d'ouverture
    D_F: float  # dépôts des entreprises, u.m. d'ouverture
    V_F: float  # valeur nette des entreprises, u.m. d'ouverture
    Pi_av: float  # profit avant impôt, u.m. par pas
    T_F: float  # impôt des entreprises, u.m. par pas
    FU: float  # profits non distribués, u.m. par pas
    Div_F: float  # dividendes des entreprises, u.m. par pas
    E_Bk: float  # fonds propres de la banque, u.m. d'ouverture
    Tr: float  # transferts, u.m. par pas
    t_cou: float  # taux de couverture des intérêts, par an
    X0: float  # D_c − D_H, u.m. d'ouverture
    A0: float  # revenu hors richesse, u.m. par pas
    c: float  # rendement marginal de la richesse net de l'érosion visée, par pas
    A0p: float  # A′, A0 net de la couverture sur X0, u.m. par pas
    cp: float  # c′, c net du taux de couverture, par pas
    nu: float  # ν, richesse visée effective ν_H e^{η_D(ϱ_D − ϱ̄_D)}, années de revenu de Haig-Simons
    k: float  # ν n_a (1 − τ_H), pas
    D1: float  # pôle de la richesse, sans dimension
    D_H: float  # dépôts des ménages, u.m. d'ouverture
    D_c: float  # dette consolidée, u.m. d'ouverture


class LeviersDeReference(NamedTuple):
    """Leviers budgétaires de référence de la dette visée (M53, P757), fractions : jamais ceux du joueur."""

    tau_H: float  # τ_H^réf, impôt des ménages, fraction de l'assiette
    tau_F: float  # τ_F^réf, impôt des entreprises, fraction de l'assiette
    theta_Tr: float  # θ_Tr^réf, transferts, fraction de la production potentielle


class RichesseIndefinie(Exception):
    """Refus typé : la richesse des ménages n'est pas définie, à D1 = 0 (`formes_sans_rappel`), ou la dette
    visée ne l'est pas, à D1 ≤ 0 ou NaN (`dette_visee`). Champ : `D1`."""

    def __init__(self, D1: float) -> None:
        super().__init__(f"richesse des ménages indéfinie : D1 = {D1!r} (sec:menages-conditions)")
        self.D1 = D1


# --- Formes fermées ------------------------------------------------------------


def facteurs(n_a: int, g_pr: float, g_N: float, pi: float) -> Facteurs:
    """Facteurs du cadre (`sec:cadre-calendrier`) : G_r, Π_p, Γ̄, γ̄, π^pas, g.

    Composés comme le moteur (P88, #233) : G_r = f(g_pr) · f(g_N) (`_facteur_g`) et
    Γ̄ = G_r · f(π̄) (`_croissance_nominale_attendue`, `nations.moteur.ouverture`), avec
    f(x) = (1 + x)^{1/n_a}, forme fermée à n_a quelconque ; égaux au bit au moteur à n_a = 12.
    g, notation (1 + g_pr)(1 + g_N) − 1, n'entre pas dans G_r ni Γ̄.
    """
    g = (1 + g_pr) * (1 + g_N) - 1
    Gr = (1 + g_pr) ** (1 / n_a) * (1 + g_N) ** (1 / n_a)
    Pp = (1 + pi) ** (1 / n_a)
    Gam = Gr * Pp
    return Facteurs(g=g, Gr=Gr, Pp=Pp, Gam=Gam, gam=Gam - 1, pis=Pp - 1)


def rho_IN(n_a: int, sigma: float, g_pr: float, g_N: float, pi: float) -> float:
    """ρ̄_IN, valeur comptable des stocks rapportée au coût du pas (`sec:production-stationnaire`).

    G_r composé comme `facteurs` et le moteur (P88, #233) : f(g_pr) · f(g_N).
    """
    Gr = (1 + g_pr) ** (1 / n_a) * (1 + g_N) ** (1 / n_a)
    Pp = (1 + pi) ** (1 / n_a)
    return 1 / (1 + (Pp - 1) * (1 + n_a * sigma / (1 + n_a * sigma * (Gr - 1))))


def rho_K(n_a: int, delta: float, g_pr: float, g_N: float, pi: float) -> float:
    """ρ̄_K, valeur comptable du capital rapportée au prix courant (`sec:production-capital`).

    G_r et Γ̄ composés comme `facteurs` et le moteur (P88, #233) : G_r = f(g_pr) · f(g_N),
    Γ̄ = G_r · f(π̄), d'où ρ̄_K = (n_a (G_r − 1) + δ) / (n_a (Γ̄ − 1) + δ), égal au bit.
    """
    Gr = (1 + g_pr) ** (1 / n_a) * (1 + g_N) ** (1 / n_a)
    Gam = Gr * (1 + pi) ** (1 / n_a)
    return (n_a * (Gr - 1) + delta) / (n_a * (Gam - 1) + delta)


def taux(entrees: EntreesStationnaires, r_neutre: float) -> Taux:
    """Étape 1 de l'ordre triangulaire : taux de l'état (BC1 au point fixe, B1, B2, E4, S1).

    `r_neutre` : r̂* de l'état (BC1). Le taux de référence de E4 lit toujours r̄ (lecture A).
    Les normes de l'état initial, ϱ̄_L = ϱ_L (M32, lecture (e)) et ϱ̄_D = ϱ_D (M54), sont les champs
    `rho_L` et `rho_D`.
    """
    pi = entrees.pi_etoile
    # sec:banque_centrale-stationnaire, sec:banque-stationnaire, sec:investissement-stationnaire
    i_CB = (1 + r_neutre) * (1 + pi) - 1
    i_ref = (1 + entrees.r_bar) * (1 + pi) - 1
    i_L = i_CB + entrees.varpi_L
    i_D = i_CB - entrees.varpi_D
    rho_L = (1 + i_L) / (1 + pi) - 1
    rho_D = (1 + i_D) / (1 + pi) - 1
    return Taux(i_CB=i_CB, i_ref=i_ref, i_L=i_L, i_D=i_D, rho_L=rho_L, rho_D=rho_D)


def formes_sans_rappel(entrees: EntreesStationnaires, r_neutre: float, rho_bar_L: float,
                       rho_bar_D: float) -> FormesSansRappel:
    """Étapes 1 à 5 de l'ordre triangulaire, du cadre à la dette consolidée D_c = D_H + X0.

    `r_neutre` : taux réel neutre de l'état (r̂* de BC1) ; `rho_bar_L` et `rho_bar_D` : normes ϱ̄_L de
    S2 et ϱ̄_D de H4. À D1 = 0 exactement, `RichesseIndefinie` ; D1 < 0 n'est pas jugé ici.
    """
    n = entrees.pas_par_an
    f = facteurs(n, entrees.g_pr, entrees.g_N, entrees.pi_etoile)
    Gr, gam, pis = f.Gr, f.gam, f.pis
    pi = entrees.pi_etoile
    # 1. Cadre et taux (BC1 au point fixe, B1, B2, E4, S1).
    t = taux(entrees, r_neutre)
    i_CB, i_ref, i_L, i_D = t.i_CB, t.i_ref, t.i_L, t.i_D
    d_rho = t.rho_L - rho_bar_L
    # 2. Offre (blocs 2, 3, 4).
    # sec:production-stationnaire, sec:travail-stationnaire, sec:prix-stationnaire
    p = entrees.p_0
    N_pa = entrees.N_pa_0
    N = (1 - entrees.U_eq) * N_pa
    pr = entrees.pr_0
    y = pr * N
    y_pot = pr * (1 - entrees.U_eq) * N_pa
    y_sur_v = 1 + n * entrees.sigma * (Gr - 1)
    v = y / y_sur_v
    UC = p / (1 + entrees.mu_bar)
    W = UC * pr
    WB = W * N
    IN_vol = n * entrees.sigma * v
    rIN = rho_IN(n, entrees.sigma, entrees.g_pr, entrees.g_N, pi)
    IN = rIN * UC * IN_vol
    dIN = gam * IN
    # sec:investissement-stationnaire
    tu = entrees.tu_bar * math.exp(entrees.zeta * d_rho)
    K_vol = n * entrees.kappa * y / tu
    rK = rho_K(n, entrees.delta, entrees.g_pr, entrees.g_N, pi)
    K = rK * p * K_vol
    I_vol = (Gr - 1 + entrees.delta / n) * K_vol
    I = p * I_vol
    ti = (I_vol / y) * math.exp(entrees.eta_r * d_rho)
    PIB = p * v + dIN
    # 3. Financement des entreprises (bloc 6) : indépendant de G et de θ_G.
    # sec:investissement-stationnaire
    L = entrees.lv_etoile * K
    D_F = entrees.nu_F * n * p * v
    V_F = K + IN + D_F - L
    Pi_av = p * v + dIN - WB - entrees.delta * K / n - i_L * L / n + i_D * D_F / n
    T_F = entrees.tau_F * Pi_av
    FU = gam * V_F
    Div_F = Pi_av - T_F - FU
    # 4. Banque (bloc 7) ; 5. ménages et impôt (blocs 5 et 9) : forme fermée linéaire de D_H.
    # sec:banque-stationnaire, sec:menages-stationnaire, sec:finances_publiques-stationnaire
    E_Bk = entrees.vartheta * L
    Tr = p * entrees.theta_Tr * y_pot
    t_cou = entrees.phi * (i_CB - i_ref)
    X0 = -L + D_F + E_Bk  # D_c = D_H + X0 (C42, E^CB = 0, B_H = 0)
    A0 = WB + Div_F + (i_CB * E_Bk + entrees.varpi_L * L + entrees.varpi_D * D_F) / n - gam * E_Bk
    c = i_CB / n - pis  # rendement marginal de la richesse (C43), net de l'érosion visée
    A0p = A0 - t_cou * X0 / n
    cp = c - t_cou / n
    # Richesse d'arrivée : V* = e^{−η_D(ϱ_D − ϱ̄_D)} V_H dans H4 (sec:menages-plan ; #340) ; à la norme,
    # le facteur vaut 1 et ν_H est retrouvé au bit.
    nu = entrees.nu_H * math.exp(entrees.eta_D * (t.rho_D - rho_bar_D))
    k = nu * n * (1 - entrees.tau_H)
    D1 = 1 - k * cp
    if D1 == 0:
        raise RichesseIndefinie(D1)
    D_H = nu * n * ((1 - entrees.tau_H) * A0p + Tr) / D1
    D_c = D_H + X0
    return FormesSansRappel(
        facteurs=f, taux=t, d_rho=d_rho, p=p, N_pa=N_pa, N=N, pr=pr, y=y, y_pot=y_pot, y_sur_v=y_sur_v, v=v,
        UC=UC, W=W, WB=WB, IN_vol=IN_vol, rho_IN=rIN, IN=IN, dIN=dIN, tu=tu, K_vol=K_vol, rho_K=rK, K=K,
        I_vol=I_vol, I=I, ti=ti, PIB=PIB, L=L, D_F=D_F, V_F=V_F, Pi_av=Pi_av, T_F=T_F, FU=FU, Div_F=Div_F,
        E_Bk=E_Bk, Tr=Tr, t_cou=t_cou, X0=X0, A0=A0, c=c, A0p=A0p, cp=cp, nu=nu, k=k, D1=D1, D_H=D_H, D_c=D_c,
    )


def dette_visee(entrees: EntreesStationnaires, leviers: LeviersDeReference) -> float:
    """Dette visée b̄, en années de production potentielle, de signe quelconque : dette consolidée de l'état
    stationnaire sans rappel à la cible de `entrees`, à r̂* = r̄, aux normes de cet état et aux leviers de
    référence (ADR 0014, annotation du 01/01/2027, point 3).

    Les leviers et les normalisations de `entrees` ne sont pas lus : p_0 = pr_0 = N^pa_0 = 1 est posé ici, et la
    valeur est la même au bit quelle que soit l'échelle du pays. Aucun effet de ζ, η_r, η_D, φ, ν_G, θ_CB ni φ_b.
    D1 > 0 est exigé (`RichesseIndefinie` sinon, NaN compris) ; les autres conditions d'existence ne sont pas
    jugées : b̄ est une fonction déclarée, non un état exécuté.
    """
    reference = replace(entrees, tau_H=leviers.tau_H, tau_F=leviers.tau_F, theta_Tr=leviers.theta_Tr,
                        p_0=1.0, pr_0=1.0, N_pa_0=1.0)
    normes = taux(reference, reference.r_bar)
    s = formes_sans_rappel(reference, reference.r_bar, normes.rho_L, normes.rho_D)
    if not s.D1 > 0:
        raise RichesseIndefinie(s.D1)
    # eq:moteur-dette-visee
    return s.D_c / (reference.pas_par_an * s.p * s.y_pot)
