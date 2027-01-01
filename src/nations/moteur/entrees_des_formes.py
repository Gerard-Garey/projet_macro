"""Entrées des formes stationnaires lues sur les tables du moteur : correspondance unique.

Contrat : ADR 0014, annotation du 01/01/2027 (Dette-2), point 1. `ENTREES_DES_TABLES` et
`entrees_des_tables`, venues de `nations.scenarios.initial`, servent l'état initial comme le
moteur : une seule correspondance des tables (`EnsembleDesParametres`) vers
`formes_stationnaires.EntreesStationnaires`. La cible π* et les normalisations p_0, pr_0, N^pa_0
sont des arguments : l'appelant dit lesquelles il prend. `leviers_de_reference` lit sur la table du
bloc 9 les leviers de la dette visée (point 6), distincts des leviers en vigueur.
"""

from __future__ import annotations

import types

from nations.moteur.formes_stationnaires import EntreesStationnaires, LeviersDeReference
from nations.moteur.parametres.ensemble import EnsembleDesParametres

# Champ d'`EntreesStationnaires` → (table de l'ensemble, champ de la table), hors normalisations :
# correspondance déclarée, que suit `entrees_des_tables` champ par champ (test de concordance). Les
# noms sont ceux des tables (ADR 0015, point 7.1) ; θ_G n'y figure pas (inconnue, S4). π* a son champ
# dans la table du bloc 8, mais sa valeur est celle que passe l'appelant.
ENTREES_DES_TABLES: types.MappingProxyType[str, tuple[str, str]] = types.MappingProxyType({
    "pas_par_an": ("cadre", "pas_par_an"),
    "g_pr": ("production", "g_pr"), "sigma": ("production", "sigma"),
    "kappa": ("production", "kappa"),
    "g_N": ("travail", "g_N"), "U_eq": ("travail", "U_eq"),
    "mu_bar": ("prix", "mu_bar"),
    "nu_H": ("menages", "nu_H"), "eta_D": ("menages", "eta_D"),
    "delta": ("investissement", "delta"), "tu_bar": ("investissement", "tu_bar"),
    "lv_etoile": ("investissement", "lv_etoile"), "nu_F": ("investissement", "nu_F"),
    "zeta": ("investissement", "zeta"), "eta_r": ("investissement", "eta_r"),
    "varpi_L": ("banque", "varpi_L"), "varpi_D": ("banque", "varpi_D"),
    "vartheta": ("banque", "vartheta"),
    "pi_etoile": ("banque_centrale", "pi_etoile"), "r_bar": ("banque_centrale", "r_bar"),
    "theta_CB": ("banque_centrale", "theta_CB"),
    "tau_H": ("finances_publiques", "tau_H"), "tau_F": ("finances_publiques", "tau_F"),
    "theta_Tr": ("finances_publiques", "theta_Tr"), "phi": ("finances_publiques", "phi"),
    "phi_b": ("finances_publiques", "phi_b"), "nu_G": ("finances_publiques", "nu_G"),
})


def entrees_des_tables(parametres: EnsembleDesParametres, *, pi_etoile: float, p_0: float,
                       pr_0: float, N_pa_0: float) -> EntreesStationnaires:
    """Entrées des formes lues sur les tables, champ par champ selon `ENTREES_DES_TABLES`
    (accès nommés, sans accès dynamique ; correspondance tenue par un test). `pi_etoile` : cible
    d'inflation, par an ; `p_0`, `pr_0`, `N_pa_0` : normalisations. Un taux typé (`TauxDeFlux`,
    `TauxDeCroissance`) passe sa valeur annuelle ; les conversions au pas sont dans les formes.
    Ni θ_G (S4) ni le π* de la table ne sont lus."""
    p = parametres
    return EntreesStationnaires(
        pas_par_an=p.cadre.pas_par_an,
        g_pr=p.production.g_pr.valeur, sigma=p.production.sigma, kappa=p.production.kappa,
        g_N=p.travail.g_N.valeur, U_eq=p.travail.U_eq,
        mu_bar=p.prix.mu_bar,
        nu_H=p.menages.nu_H, eta_D=p.menages.eta_D,
        delta=p.investissement.delta.valeur, tu_bar=p.investissement.tu_bar,
        lv_etoile=p.investissement.lv_etoile, nu_F=p.investissement.nu_F,
        zeta=p.investissement.zeta, eta_r=p.investissement.eta_r,
        varpi_L=p.banque.varpi_L.valeur, varpi_D=p.banque.varpi_D.valeur,
        vartheta=p.banque.vartheta,
        pi_etoile=pi_etoile, r_bar=p.banque_centrale.r_bar.valeur,
        theta_CB=p.banque_centrale.theta_CB,
        tau_H=p.finances_publiques.tau_H, tau_F=p.finances_publiques.tau_F,
        theta_Tr=p.finances_publiques.theta_Tr, phi=p.finances_publiques.phi,
        phi_b=p.finances_publiques.phi_b.valeur, nu_G=p.finances_publiques.nu_G,
        p_0=p_0, pr_0=pr_0, N_pa_0=N_pa_0)


def leviers_de_reference(parametres: EnsembleDesParametres) -> LeviersDeReference:
    """Leviers de référence de la dette visée, lus sur la table du bloc 9 (P757)."""
    table = parametres.finances_publiques
    return LeviersDeReference(tau_H=table.tau_H_ref, tau_F=table.tau_F_ref, theta_Tr=table.theta_Tr_ref)
