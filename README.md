# Polytropic pour Home Assistant

Intégration communautaire non officielle • Polyconnect v1 • **0.1.0 alpha**

Détection de la PAC et création des capteurs vérifiées sous Home Assistant 2026.12.2. Les mesures en ligne et le pilotage restent à valider.
Internet requis. Une seule clé pour toutes les PAC sélectionnées.

## Installation via HACS (Marketplace)

Ajouter ce dépôt personnalisé pour faire apparaître l’intégration dans la recherche HACS.

1. Ouvrir **HACS → ⋮ → Dépôts personnalisés**.
2. Coller `https://github.com/samothb74/ha-polytropic` dans le champ **Dépôt**.
3. Choisir le type **Intégration**, puis cliquer sur **Ajouter**.
4. Rechercher **Polytropic Polyconnect** dans HACS, ouvrir sa fiche et cliquer sur **Télécharger**.
5. Redémarrer Home Assistant, puis passer à la [configuration](#configuration).

## Installation manuelle (alternative)

1. Télécharger et décompresser [la branche main](https://github.com/samothb74/ha-polytropic/archive/refs/heads/main.zip).
2. Copier le dossier `custom_components/polytropic` dans `/config/custom_components/`. Vérifier que le fichier `/config/custom_components/polytropic/manifest.json` existe.
3. Redémarrer Home Assistant.

## Configuration

1. Dans Polyconnect, ouvrir le compte puis **Domotique → Créer une clé d’accès**. Choisir les PAC et les droits. Conserver la clé en lieu sûr, elle est affichée une seule fois.
2. Dans Home Assistant, ouvrir **Paramètres → Appareils et services → Ajouter une intégration → Polytropic Polyconnect**. Coller la clé sans préfixe Bearer. Cocher le pilotage uniquement avec une clé Lecture + pilotage.

Ne jamais communiquer la clé dans une issue. Protéger la configuration et les sauvegardes Home Assistant.

## Premier essai

> **Hivernage** — Si la PAC est hors tension et que Polyconnect la signale hors ligne, le capteur **Connexion** affiche « Désactivé » et les autres capteurs restent indisponibles. Après la remise sous tension, vérifier la reconnexion dans Polyconnect puis attendre le prochain rafraîchissement de Home Assistant (toutes les cinq minutes).

Comparer les températures entrée, sortie et air, le débit, la connexion, le dégivrage et le compteur d’alarmes à l’application. Attendre un cycle de cinq minutes. Une donnée inconnue peut rester vide.

Les commandes sont séparées. Le sélecteur de mode ne démarre pas une PAC arrêtée. Utiliser l’interrupteur pour démarrer. En mode auto, seule la régulation smart est acceptée. Les seuils solaires ne sont proposés que si la PAC les annonce. Pour tester la consigne, relever sa valeur, modifier d’un pas dans les limites de la machine puis vérifier dans Polyconnect et restaurer la valeur initiale. En cas de délai, vérifier l’état avant de réessayer.

## Limites

288 lectures groupées par jour en continu, plus découverte et vérifications après commande. Quotas par défaut de 500 lectures/jour par clé, 5 écritures/minute par PAC et 150 changements/semaine par paramètre et par PAC. Éviter les automatisations répétitives. Une limitation peut temporairement bloquer toutes les commandes de la PAC. Recharger l’intégration après changement de capacités. Pas encore de carte climate, historique importé ou détail des alarmes.

## Développement

Tests hors ligne avec `python -m unittest discover -s tests`. Pour proposer une modification, créer un fork et ouvrir une pull request. Ne joindre aucun identifiant, numéro de série ou journal non expurgé.
