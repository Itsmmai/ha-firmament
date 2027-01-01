# Mode d'emploi de Firmament

[English](manual.md) · [Nederlands](handleiding.md) · [Deutsch](anleitung.md) · [Retour au README](../README.md)

## Installation

1. **Paramètres → Marketplace**
2. Cherchez **Firmament**
3. Téléchargez-le et redémarrez Home Assistant

Versions plus anciennes : **HACS** → cherchez **Firmament** → téléchargez puis redémarrez.

Ensuite : **Paramètres → Appareils et services → Ajouter une intégration → Firmament** et choisissez votre entité météo. Nécessite Home Assistant 2026.10 ou plus récent.

## Exemples

<img src="images/example-moon-fr.jpg" width="32%" alt="Pleine lune">
<img src="images/example-snow-fr.jpg" width="32%" alt="Neige">
<img src="images/example-thunder-fr.jpg" width="32%" alt="Orage et pluie">
<img src="images/example-lunar-new-year-fr.jpg" width="32%" alt="Nouvel An chinois">
<img src="images/example-birthday-fr.jpg" width="32%" alt="Anniversaire">

## Réglages

Ouvrez **Paramètres → Appareils et services → Firmament → Configurer**. Le menu propose *Général*, *Météo*, *Ciel et feux d'artifice* et *Jours spéciaux*. Chaque écran est enregistré avec **Enregistrer et retour** et vous ramène à son menu. **Terminé** ferme la fenêtre.

Pour changer l'entité météo par défaut, utilisez **Reconfigurer**.

### Général

| Réglage | Effet |
|---|---|
| Soleil | Entité qui détermine s'il fait nuit (`sun.sun`) |
| Opacité, images par seconde | Visibilité et fluidité |
| Intensité | Plus ou moins de particules |
| La neige et la pluie suivent le vent réel | Utilise la vitesse et la direction du vent de l'entité météo |
| Arrêter après (minutes) | Met fin à un effet après cette durée (0 = jamais) |
| Durée en secondes après ouverture | Mode court : joue après l'ouverture d'une page ou quand le temps change (0 = toujours) |
| Heures calmes à partir de / jusqu'à | Aucun effet pendant ces heures (identique = aucune) |
| Respecter la réduction des animations | Pas d'animation sur les appareils qui demandent moins de mouvement |
| Seulement sur ces tableaux de bord | Choisissez des tableaux de bord ou des onglets (vide = partout) |
| Pas pour ces utilisateurs | Les écrans où l'un de ces utilisateurs est connecté n'affichent rien, par exemple une tablette avec son propre compte |

### Par effet

Chaque effet a **Activé** et **Déclencheur personnel**. Avec un déclencheur personnel, son état remplace la règle normale : `on` affiche l'effet. Les effets météo peuvent aussi utiliser leur propre entité météo.

### Astuce : votre pluviomètre et votre anémomètre

Une station météo dans votre jardin sait mieux qu'un service météo ce qui se passe chez vous. Dans **Paramètres → Appareils et services → Entrées → Créer une entrée → Modèle → Capteur binaire**, créez deux capteurs avec vos propres entités à la place de ces exemples. Réglez dans les options avancées un **délai d'extinction** de 10 minutes pour éviter le clignotement.

Pluie (mais pas en cas de neige) et vent (dès 20 km/h ou rafales dès 40 km/h) :

```jinja
{{ states('sensor.votre_pluviometre') | float(0) > 0
   and states('sensor.votre_temperature_exterieure') | float(99) > 1
   and not is_state('weather.maison', 'snowy') }}
```

```jinja
{{ states('sensor.votre_vitesse_vent') | float(0) >= 20
   or states('sensor.vos_rafales') | float(0) >= 40 }}
```

La ligne de température bloque la pluie à 1 °C ou moins. C'est une règle approximative, pas une mesure.

**Neige :** la ligne avec `snowy` bloque la pluie tant que votre service météo annonce de la neige. Le pluviomètre ne fait pas la différence. Si vous avez votre propre capteur de neige, ajoutez-le : `and is_state('binary_sensor.votre_capteur_neige', 'off')`.

Choisissez ensuite ces capteurs dans Firmament comme **Déclencheur personnel** pour **Pluie** et **Vent**. La neige qui fond dans le pluviomètre peut encore compter comme pluie après une chute de neige.

## Quand un effet apparaît-il ?

| Effet | Apparaît quand | Source |
|---|---|---|
| Neige | De la neige est prévue aujourd'hui ou tombe en ce moment (au choix ; neige fondue en option) | Entité météo |
| Orage | Le temps actuel est `lightning` ou `lightning-rainy` | Entité météo |
| Pluie | `rainy`, `pouring` ou `lightning-rainy` ; deux fois plus dense en cas d'averse forte | Entité météo |
| Brouillard | `fog` | Entité météo |
| Grêle | `hail` | Entité météo |
| Vent | `windy` ou `windy-variant`, ou la vitesse du vent atteint votre seuil (40 km/h) | Entité météo |
| Nuages | `cloudy` ou `partlycloudy` | Entité météo |
| Soleil | De jour et `sunny` | Entité météo, soleil |
| Étoiles | La nuit par ciel dégagé | Entité météo, soleil |
| Lune | La phase choisie : pleine lune seulement (par défaut), pleine lune et quartiers, ou chaque nuit. Dessinée sous sa forme réelle ; la nuit par défaut | Calculée |
| Éclipse (désactivée par défaut) | Une éclipse de Soleil ou de Lune visible depuis votre position | Calculée |
| Pluie de météores | Un essaim est à son maximum et son radiant est au-dessus de l'horizon, la nuit par défaut | Calendrier intégré ou votre capteur |
| Feux d'artifice | Le 31 décembre et vos dates supplémentaires, de 23:00 à 02:00 par défaut | Horloge de Home Assistant |
| Ballons | À vos dates, ou pour un anniversaire dans votre calendrier | Horloge et calendrier de Home Assistant |
| Confettis, cœurs, Halloween, Saint-Nicolas, Noël | À vos dates (`MM-JJ`) | Horloge de Home Assistant |
| Nouvel An chinois (désactivé par défaut) | Dès la veille, par défaut jusqu'au Nouvel An (15 jours au maximum). Lanternes avec l'animal de l'année | Calendrier chinois intégré (2027-2040) |

Dates par défaut : confettis `04-27`, cœurs `02-14`, Halloween `10-31`, Saint-Nicolas `12-05`, Noël `12-24 12-25 12-26`. Les ballons n'ont pas de date par défaut.

La précision de la météo dépend de votre intégration météo. La mention de la source et les conditions de ce fournisseur s'appliquent.

## Calendrier

Choisissez un ou plusieurs calendriers sous *Jours spéciaux → Anniversaires (ballons)*. Tant qu'un événement est en cours :

- *anniversaire*, *birthday*, *verjaardag*, *jarig* ou *Geburtstag* dans le titre affiche des ballons ;
- `sky:<effet>` dans le titre affiche cet effet, par exemple `sky:confetti`.

L'effet lui-même doit être activé.

## Éclipses

Firmament calcule les positions du Soleil et de la Lune pour l'emplacement de votre Home Assistant. Une éclipse n'apparaît que tant qu'elle y est visible : le Soleil (ou la Lune éclipsée) doit être au-dessus de l'horizon. Les éclipses lunaires pénombrales sont omises. Les heures sont exactes à quelques minutes près, la couverture à quelques pour cent près. Les nuages ne sont pas pris en compte. **Ne regardez jamais le Soleil sans lunettes d'éclipse.**

## Pluies de météores

Le calendrier intégré contient huit essaims avec leur maximum annuel, d'après le [IMO Meteor Shower Calendar](https://www.imo.net/resources/calendar/). Les taux valent pour un ciel idéal (ZHR) ; les nuages, le clair de lune et la pollution lumineuse ne sont pas pris en compte. Le taux est corrigé selon la hauteur de l'essaim à votre emplacement (désactivable).

Firmament ne télécharge rien sur Internet et lit uniquement votre propre Home Assistant, à une exception près : la liste des essaims de meteorshowercal.com décrite ici.

À la place de la liste intégrée, vous pouvez choisir [meteorshowercal.com](https://meteorshowercal.com/) (CC BY 4.0) dans **Liste des essaims**. Firmament télécharge les essaims une fois par semaine et calcule lui-même les dates des maximums de l'année en cours. Votre position n'est pas envoyée. Si le téléchargement échoue, le calendrier intégré est utilisé. Un capteur de météores choisi reste prioritaire.

Vous pouvez aussi choisir un capteur ou un nombre qui indique les météores par heure. L'effet apparaît à partir du taux minimal réglé ; plus de météores donnent des traînées plus nombreuses et plus rapides.

### Exemple de capteur : Global Meteor Network (facultatif)

Ne fait pas partie de Firmament. Ajoutez l'intégration **Scrape** avec `https://globalmeteornetwork.org/flux/`, puis un capteur avec le sélecteur `text:-soup-contains('meteors/hr')` et le modèle de valeur `{{ value | regex_findall_index('([0-9]+)[^0-9]{0,5}meteors/hr') }}`. C'est une prévision pour les 24 prochaines heures, pas un comptage en direct, et il cesse de fonctionner si la page change. Citez le [Global Meteor Network](https://globalmeteornetwork.org/) et vérifiez ses conditions.

## Entités

- Un capteur binaire par effet, utilisable dans les automatisations
- Un interrupteur pour afficher ou masquer tous les effets
- Une liste **Démo** : affiche un effet ou tous les effets sur chaque écran, sans tenir compte des règles

## Déplacer la lune

Maintenez le doigt sur la lune (ou l'éclipse) puis faites-la glisser où vous voulez. Les boutons la rendent plus petite, plus grande, plus pâle ou plus vive. **Par défaut** rétablit tout, **OK** ferme. Le réglage est mémorisé par appareil et par navigateur. Un simple toucher atteint toujours la carte en dessous.

## Règles propres à chaque effet

Chaque effet propose en bas le bloc **Règles propres** : intensité, visibilité, durée, temps de lecture, heures calmes et tableaux de bord. Ne remplissez que ce qui doit différer ; un champ vide suit **Général**. Une liste propre de tableaux de bord (seulement ou pas) remplace les deux listes générales. Le champ « Pas sur ces tableaux de bord » affiche l'effet partout sauf là. Exemple : la pluie à 0,5 donne moitié moins de pluie, le reste ne change pas.

## Par écran

À ajouter à l'adresse d'un tableau de bord :

| Ajout | Résultat |
|---|---|
| `?firmament=off` | Cet appareil n'affiche rien, même plus tard |
| `?firmament=on` | Réactive l'affichage |
| `?firmament=all` ou `?firmament=snow,moon` | Aperçu sur cet écran seulement |
| `?firmament=meteors&rate=150` | Aperçu avec un taux de météores |

Noms des effets : `snow`, `rain`, `thunder`, `fog`, `hail`, `wind`, `clouds`, `sun`, `stars`, `moon`, `eclipse`, `meteors`, `fireworks`, `balloons`, `confetti`, `hearts`, `halloween`, `sinterklaas`, `christmas`, `lanterns`.

## Dépannage

**Rien ne s'affiche.** Vérifiez dans cet ordre :

1. L'effet est-il activé et son capteur binaire sur « on » ?
2. L'interrupteur Firmament est-il activé ?
3. Est-ce une heure calme ?
4. Ce tableau de bord est-il autorisé sous *Seulement sur ces tableaux de bord* ?
5. Cet appareil a-t-il été désactivé avec `?firmament=off` ?
6. L'appareil demande-t-il une réduction des animations ?

**Rien n'a changé après une mise à jour.** Redémarrez Home Assistant et rechargez la page (dans l'application : fermez-la et rouvrez-la).

## Suppression

Supprimez Firmament sous **Appareils et services**, retirez-le dans la Marketplace (ou HACS) et redémarrez Home Assistant.
