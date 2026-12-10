import csv
import os
import random
import time

#"test chiara : bonne réception du code"


# ---------- Paramètres (cahier des charges) ----------
FICHIER_CSV = "mesures.csv"
PERIODE_MESURE = 10          # s : une mesure toutes les 10 s
SEUIL_REGLEMENTAIRE = 25     # µSv/h : limite réglementaire atteinte
SEUIL_ALARME = 30            # µSv/h : sonnerie pour alerter les radiologues


# ---------- Fichier CSV ----------
def creer_csv(nom_fichier):
    """Crée un CSV vide avec 2 colonnes (écrase l'ancien fichier)."""
    with open(nom_fichier, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["temps (s)", "debit de dose (uSv/h)"])


def enregistrer_mesure(nom_fichier, temps, valeur):
    """Ajoute une ligne (temps, valeur) à la fin du CSV."""
    with open(nom_fichier, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([round(temps, 1), valeur])


# ---------- Sonde ----------
def lire_debit_dose():
    """
    Renvoie le débit de dose détecté (µSv/h).
    À REMPLACER par la vraie lecture de la sonde Carmelec
    (GPIO, port série, I2C... selon le modèle).
    Pour l'instant : valeur simulée pour tester le programme.
    """
    return round(random.uniform(0, 35), 2)


# ---------- Alertes ----------
def notifier_limite_atteinte(valeur):
    print(f"[ALERTE] Limite réglementaire atteinte : {valeur} µSv/h (>= {SEUIL_REGLEMENTAIRE})")


def declencher_sonnerie():
    """
    Active l'alarme sonore.
    Sur Raspberry Pi, exemple avec un buzzer sur la broche GPIO 18 :

        from gpiozero import Buzzer
        buzzer = Buzzer(18)
        buzzer.on(); time.sleep(2); buzzer.off()
    """
    print("[SONNERIE] Alarme déclenchée : opérateurs, évacuez la zone !")


# ---------- Programme principal ----------
def main():
    creer_csv(FICHIER_CSV)
    t_debut = time.time()   # variable de temps de référence

    try:
        while True:
            debut_cycle = time.time()
            temps = debut_cycle - t_debut          # temps écoulé (s)

            valeur = lire_debit_dose()             # variable locale à la fonction
            enregistrer_mesure(FICHIER_CSV, temps, valeur)
            print(f"t = {temps:.0f} s | {valeur} µSv/h")

            if valeur >= SEUIL_ALARME:
                notifier_limite_atteinte(valeur)   # le seuil 30 dépasse aussi 25
                declencher_sonnerie()
            elif valeur >= SEUIL_REGLEMENTAIRE:
                notifier_limite_atteinte(valeur)

            # Attendre la fin des 10 s (en tenant compte du temps de traitement)
            reste = PERIODE_MESURE - (time.time() - debut_cycle)
            if reste > 0:
                time.sleep(reste)

    except KeyboardInterrupt:
        print("\nArrêt du programme. Mesures enregistrées dans", FICHIER_CSV)


if __name__ == "__main__":
    main()
