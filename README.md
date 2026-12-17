<p align="center">
  <img src="custom_components/polytropic/brand/icon.png" width="88" alt="Polytropic Polyconnect">
</p>

<h1 align="center">Polytropic · Home Assistant</h1>

<p align="center">
  <a href="https://github.com/samothb74/ha-polytropic/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/samothb74/ha-polytropic?style=flat-square&color=007e84"></a>
  <a href="https://github.com/samothb74/ha-polytropic/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/samothb74/ha-polytropic?style=flat-square&color=216793"></a>
  <a href="https://github.com/samothb74/ha-polytropic/issues"><img alt="Open issues" src="https://img.shields.io/github/issues/samothb74/ha-polytropic?style=flat-square"></a>
  <img alt="HACS custom repository" src="https://img.shields.io/badge/HACS-Custom-ef9421?style=flat-square">
  <img alt="Alpha" src="https://img.shields.io/badge/Status-Alpha-8256aa?style=flat-square">
</p>

**[Français](#français) · [English](#english)** &nbsp; · &nbsp; [Tableau de bord PAC](#tableau-de-bord-pac) · [Dashboard](#dashboard)

Surveillez et pilotez vos pompes à chaleur de piscine Polytropic depuis Home Assistant.  
Monitor and control your Polytropic pool heat pumps from Home Assistant.

| 1 · Installer via HACS / Install via HACS | 2 · Après redémarrage / After restart |
| :---: | :---: |
| [![Ouvrir le dépôt dans HACS / Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=samothb74&repository=ha-polytropic&category=integration) | [![Ajouter Polytropic / Add Polytropic](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=polytropic) |

## Français

Intégration communautaire non officielle utilisant **Polyconnect API v1**. Une connexion Internet et une clé d’accès couvrant les PAC souhaitées sont nécessaires.

> **Version alpha.** La détection, les entités et l’affichage des dernières mesures hors ligne ont été observés sur Home Assistant 2026.12.2 avec les versions précédentes. Le rendu Premium et le pilotage sur une PAC en service restent à valider.

### Installation via HACS

1. Utilisez le premier bouton ci-dessus. Ajoutez le dépôt personnalisé, puis téléchargez **Polytropic Polyconnect** dans HACS.
2. Redémarrez Home Assistant.
3. Dans votre compte Polyconnect, ouvrez **Domotique → Créer une clé d’accès**. Sélectionnez les PAC et les droits. Enregistrez la clé en lieu sûr dès son affichage.
4. Utilisez le second bouton ou ouvrez **Paramètres → Appareils et services → Ajouter une intégration → Polytropic Polyconnect**. Collez la clé sans préfixe `Bearer`. Activez les commandes uniquement avec une clé **Lecture + pilotage**.

**Si le premier bouton ne fonctionne pas**, ouvrez **HACS → ⋮ → Dépôts personnalisés**. Ajoutez `https://github.com/samothb74/ha-polytropic` avec le type **Intégration**, puis reprenez le téléchargement.

**Sans HACS**, décompressez le code source de la [dernière version](https://github.com/samothb74/ha-polytropic/releases/latest) et copiez `custom_components/polytropic` dans `/config/custom_components/`. Vérifiez la présence de `/config/custom_components/polytropic/manifest.json`, puis reprenez à l’étape 2.

**Mise à jour** · Mettez à jour dans HACS et redémarrez Home Assistant. Gardez la configuration existante. Pour bénéficier du nouveau tableau de bord, générez-le de nouveau.

### Tableau de bord PAC

**0.4.1 · Scène animée facultative** — Le tableau Premium affiche les jauges par défaut. Pour activer la scène, cochez **Afficher la scène animée** ou ajoutez `animated_scene: true` sous `data` dans l’action Premium. Pour retirer la scène d’un tableau 0.4.0, régénérez-le sans cette option et remplacez sa configuration après sauvegarde. La carte locale est chargée au redémarrage. Actualisez le navigateur puis régénérez le tableau Premium. La couleur du ciel suit la température extérieure. Le sourire de la goutte ou du nuage désigne le côté le plus chaud. La comparaison utilise l’entrée d’eau et l’air du même relevé. Le ventilateur illustre la marche déclarée, sans mesure de vitesse. Il s’arrête en hivernage, défaut, dégivrage ou sans données récentes. Les anciennes valeurs sont horodatées. La carte respecte la préférence de réduction des animations. En cas de carte introuvable, rechargez la page sans cache. Le tableau natif reste disponible.

| Variante | Prérequis | Affichage |
| --- | --- | --- |
| Native | Cartes Home Assistant | État, températures, thermostat, historique sur 24 h et quotas |
| Premium | Mushroom, ApexCharts Card et card-mod via HACS | Jauges ou scène animée, relevé horodaté, écart entrée/sortie en présence de débit et courbes sur 24 h, 7 ou 14 jours |

Dans **Outils de développement → Actions**, choisissez le mode YAML et exécutez un seul bloc.

**Native**

```yaml
action: polytropic.dashboard
data:
  language: fr
```

**Premium**

```yaml
action: polytropic.dashboard_premium
data:
  language: fr
```

1. Copiez la réponse complète avec `title: PAC` et `views:`. L’action ne modifie aucun tableau de bord et n’envoie aucune commande.
2. Dans **Paramètres → Tableaux de bord**, créez un tableau vide nommé **PAC**. Ouvrez-le puis sélectionnez **Crayon → ⋮ → Éditeur de configuration brute**.
3. Collez la réponse dans ce nouveau tableau et enregistrez. Conservez une copie de vos personnalisations avant toute modification ultérieure.

Une vue est générée par PAC. Répétez l’opération après un changement d’identifiants, d’appareils ou d’options de pilotage. Les deux actions acceptent `language: fr` (par défaut) ou `language: en`. Choisissez la langue de votre profil Home Assistant, qui détermine les états et dates. Les tableaux déjà enregistrés doivent être régénérés.

Les graphiques utilisent **Recorder et History**. Pour afficher 14 jours complets, conservez au moins 14 jours de mesures locales. Vérifiez le chargement des trois ressources Premium si une carte est introuvable. Les courbes sont masquées hors ligne et en hivernage.

### Pilotage et hivernage

- **Premier essai** · Comparez les températures d’entrée, de sortie et d’air, le débit, le dégivrage et les alarmes à Polyconnect après cinq minutes. Pour tester la consigne, modifiez-la d’un pas, vérifiez la valeur dans l’application puis rétablissez la consigne initiale. En cas de délai, vérifiez l’état avant de réessayer.
- **Thermostat** · Sélectionner chauffage, refroidissement ou auto sur le thermostat démarre la PAC. Le sélecteur de mode séparé prépare le prochain démarrage sans allumer la PAC. En mode auto, seule la régulation Smart est acceptée. Les seuils solaires dépendent du modèle.
- **Hivernage** · Dans **Paramètres → Appareils et services → Polytropic Polyconnect → Configurer**, activez l’hivernage pour toutes les PAC de la clé. Cette option bloque le pilotage et passe à une lecture par heure sans couper l’alimentation. Désactivez-la à la remise en service. Une déconnexion seule ne change pas la fréquence.
- **Données anciennes** · Hors ligne ou après 20 minutes sans mesure récente, les commandes sont bloquées. Les dernières températures et la consigne restent dans des capteurs séparés avec la date du relevé. Sans relevé antérieur, les valeurs restent inconnues.
- **Alertes** · Deux capteurs signalent les alarmes actives et l’expiration de la clé dans les 30 jours. Vous pouvez les utiliser dans vos automatisations. Aucun message externe n’est envoyé automatiquement.

### Quotas et limites

En continu, comptez 288 lectures groupées par jour en saison ou 24 en hivernage, plus la découverte et les vérifications après commande. Les limites par défaut sont de 500 lectures par jour et par clé, 5 écritures par minute et par PAC, et 150 changements hebdomadaires par paramètre et par PAC. Évitez les automatisations répétitives. Une limite atteinte peut bloquer temporairement les commandes.

Les quotas et l’expiration sont vérifiés toutes les 30 minutes en saison, toutes les heures en hivernage et après une commande confirmée. Rechargez l’intégration après un changement de capacités. L’historique du cloud et le détail des alarmes ne sont pas importés.

### Contribution

Créez un fork et proposez une pull request. Lancez les tests hors ligne avec `python -m unittest discover -s tests`. Protégez les sauvegardes et masquez les clés, identifiants et numéros de série avant de partager des captures, configurations ou journaux.

---

## English

This unofficial community integration uses **Polyconnect API v1**. You need Internet access and one API key covering the heat pumps you want to monitor.

> **Alpha release.** Device discovery, entities and offline readings were observed on Home Assistant 2026.12.2 with earlier versions. The Premium layout and live heat pump controls still need field testing.

### Install with HACS

1. Use the first button above to add the custom repository. Download **Polytropic Polyconnect** in HACS.
2. Restart Home Assistant.
3. In your Polyconnect account, open **Home automation → Create an access key**. Select your pumps and permissions. Save the key securely as soon as it appears.
4. Use the second button above or go to **Settings → Devices & services → Add integration → Polytropic Polyconnect**. Paste the key without the `Bearer` prefix. Only enable controls with a **Read + control** key.

**If the first button does not work**, open **HACS → ⋮ → Custom repositories**. Add `https://github.com/samothb74/ha-polytropic` as an **Integration**, then download it.

**Without HACS**, extract the [latest release](https://github.com/samothb74/ha-polytropic/releases/latest) source code and copy `custom_components/polytropic` into `/config/custom_components/`. Check that `/config/custom_components/polytropic/manifest.json` exists, then continue from step 2.

**Upgrading** · Update in HACS and restart Home Assistant. Keep your existing configuration. Regenerate the dashboard to use the new layout.

### Dashboard

**0.4.1 · Optional animated scene** — Premium uses gauges by default. Select **Show animated scene** or add `animated_scene: true` under `data` in the Premium action. To remove the scene from a 0.4.0 dashboard, back it up, regenerate without this option and replace its configuration. Restart Home Assistant, refresh the browser and regenerate the Premium dashboard. The sky follows outdoor temperature. The smiling droplet or cloud indicates which is warmer, based on inlet water and air readings from the same sample. Fan motion illustrates reported power, not measured RPM. It stops in winter mode, during faults or defrost, or when readings are stale. The scene supports reduced motion. Hard refresh if the bundled card is missing. The native dashboard is still available.

| Layout | Requirements | Features |
| --- | --- | --- |
| Native | Built-in Home Assistant cards | Status, temperatures, thermostat, 24-hour history and quotas |
| Premium | Mushroom, ApexCharts Card and card-mod from HACS | Gauges or animated scene, timestamped readings, inlet/outlet difference when water flows and 24-hour, 7-day or 14-day charts |

In **Developer tools → Actions**, switch to YAML mode and run one of the following blocks.

**Native**

```yaml
action: polytropic.dashboard
data:
  language: en
```

**Premium**

```yaml
action: polytropic.dashboard_premium
data:
  language: en
```

1. Copy the entire response including `title: PAC` and `views:`. The action does not modify any dashboard or send device commands.
2. Under **Settings → Dashboards**, create a blank dashboard called **PAC**. Open it and select **Pencil → ⋮ → Raw configuration editor**.
3. Paste the response into the new dashboard and save. Back up any customizations before making further changes.

Each pump gets its own view. Regenerate the dashboard if entity IDs, devices or control options change. Both actions accept `language: fr` (default) or `language: en`. Match your Home Assistant profile language, which controls states and dates. Regenerate previously saved dashboards.

Charts use **Recorder and History**. Retain at least 14 days of local measurements for the full two-week view. If a Premium card is missing, check that all three resources are loaded in your browser. Charts are hidden when offline or in winter mode.

### Controls and winter mode

- **First test** · After five minutes, compare inlet, outlet and outdoor temperatures, flow, defrost and alarms with Polyconnect. To test the setpoint, change it by one step, verify the result in the app and restore the original setting. Check the state before retrying a delayed command.
- **Thermostat** · Selecting heat, cool or auto on the thermostat starts the pump. The separate mode selector prepares the next start without turning the pump on. Auto mode requires Smart regulation. Solar thresholds depend on the model.
- **Winter mode** · Under **Settings → Devices & services → Polytropic Polyconnect → Configure**, enable winter mode for all pumps on the key. It blocks controls and polls hourly without physically powering off the pump. Disable it when reopening the pool. Going offline alone does not change the polling interval.
- **Stale readings** · Controls are blocked while offline or when readings are over 20 minutes old. Separate sensors retain the last temperatures, setpoint and timestamp. Values remain unknown until a reading is available.
- **Alerts** · Two problem sensors flag active alarms and keys expiring within 30 days. Use them in automations if desired. No external messages are sent automatically.

### Quotas and limitations

Continuous polling uses 288 grouped reads per day in season or 24 in winter mode, plus discovery and post-command checks. Default limits are 500 daily reads per key, 5 writes per minute per pump and 150 weekly changes per setting per pump. Avoid repetitive automations. Rate limits can temporarily block controls.

Quota and expiry checks run every 30 minutes in season, hourly in winter mode and after confirmed commands. Reload the integration if device capabilities change. Cloud history and detailed alarm records are not imported.

### Contributing

Fork this repository and open a pull request. Run offline tests with `python -m unittest discover -s tests`. Protect your backups and remove API keys, identifiers and serial numbers from screenshots, configuration and logs before sharing.
