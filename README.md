# Polytropic pour Home Assistant

Intégration communautaire non officielle • Polyconnect v1 • **0.2.0 alpha**

Sur la version 0.1.0, détection de la PAC et création des capteurs et commandes vérifiées sous Home Assistant 2026.12.2. Les mesures en ligne et le pilotage restent à valider.
Internet requis. Une seule clé pour toutes les PAC sélectionnées.

## Nouveautés de la version 0.2.0

- Tableau de bord PAC généré à partir des identifiants de votre installation.
- Thermostat natif avec température d’entrée d’eau, consigne et modes selon le modèle. Choisir un mode sur le thermostat démarre la PAC. Le sélecteur de mode séparé permet de préparer le prochain démarrage.
- Dernières températures et consigne mémorisées séparément, date de mesure, connexion et fraîcheur des données.
- Quota de lecture et expiration de la clé actualisés toutes les 30 minutes et après une commande confirmée.
- Pilotage modifiable dans les options de l’intégration. L’option ne change pas les droits de la clé.

**Mise à jour depuis la 0.1.0** — Mettre à jour dans HACS puis redémarrer Home Assistant. Conserver la configuration existante. Passer ensuite au [tableau de bord PAC](#tableau-de-bord-pac).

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

## Tableau de bord PAC

Utiliser Home Assistant 2026.12.2 comme version de référence. Toutes les cartes sont natives. Aucun module graphique HACS, Mushroom ou card-mod nécessaire. L’historique sur 24 h utilise Recorder et History. Si vous les avez désactivés ou exclu les capteurs, le graphique sera vide.

1. Ouvrir **Outils de développement → Actions**, passer en mode YAML et exécuter ce bloc.

```yaml
action: polytropic.dashboard
data: {}
```

2. Copier toute la réponse contenant `title: PAC` et `views:` (le JSON est aussi accepté). Ne pas copier la commande elle-même.
3. Dans **Paramètres → Tableaux de bord**, ajouter un tableau de bord vide nommé **PAC** et l’afficher dans la barre latérale.
4. Ouvrir ce nouveau tableau de bord, cliquer sur le crayon puis **⋮ → Éditeur de configuration brute**. Remplacer uniquement le contenu du nouveau tableau de bord par la réponse, puis enregistrer. Ne pas remplacer un tableau de bord existant.
5. Relancer l’action et recopier sa réponse si les identifiants, les appareils ou les options de pilotage changent.

Une vue par PAC. Les commandes apparaissent seulement avec le pilotage activé et une mesure récente. L’action n’écrit aucun fichier et n’envoie aucune commande. Sa réponse peut contenir les identifiants de vos entités, à masquer avant tout partage.

## Premier essai

> **Hivernage** — Si la connexion est coupée ou la mesure a plus de 20 minutes, les commandes sont bloquées. Les dernières températures connues restent dans des capteurs distincts avec la date du relevé. Sans mesure enregistrée ni donnée antérieure fournie par Polyconnect, elles restent inconnues. Après la remise sous tension, attendre une nouvelle remontée et le rafraîchissement (cinq minutes).

Comparer les températures entrée, sortie et air, le débit, la connexion, le dégivrage et le compteur d’alarmes à l’application. Attendre un cycle de cinq minutes. Une donnée inconnue peut rester vide.

Les commandes sont séparées. Le sélecteur de mode ne démarre pas une PAC arrêtée. Utiliser l’interrupteur pour démarrer. En mode auto, seule la régulation smart est acceptée. Les seuils solaires ne sont proposés que si la PAC les annonce. Pour tester la consigne, relever sa valeur, modifier d’un pas dans les limites de la machine puis vérifier dans Polyconnect et restaurer la valeur initiale. En cas de délai, vérifier l’état avant de réessayer.

## Limites

288 lectures groupées par jour en continu, plus découverte et vérifications après commande. Quotas par défaut de 500 lectures/jour par clé, 5 écritures/minute par PAC et 150 changements/semaine par paramètre et par PAC. Éviter les automatisations répétitives. Une limitation peut temporairement bloquer toutes les commandes de la PAC. Recharger l’intégration après changement de capacités. Le graphique exploite l’historique local. L’intégration ne récupère pas encore l’historique du cloud ni le détail des alarmes.

## Développement

Tests hors ligne avec `python -m unittest discover -s tests`. Pour proposer une modification, créer un fork et ouvrir une pull request. Ne joindre aucun identifiant, numéro de série ou journal non expurgé.
