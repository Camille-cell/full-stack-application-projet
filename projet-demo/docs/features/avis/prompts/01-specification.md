# 01 — Spécification fonctionnelle

## Métadonnées

- **Date de la conversation :** 2026-12-18.
- **Rôle observé :** assistant Copilot en session de cadrage fonctionnel. Le transcript disponible ne donne pas de nom d’agent spécialisé.
- **Source :** session locale « Cadrage fonctionnalité pour GearShare », `e922d5a1-a279-4635-9544-0f2366080508`; tours horodatés en UTC.
- **Objectif :** explorer progressivement le problème, puis produire et corriger une fiche exploitable sans commencer l’implémentation.
- **Fichiers concernés :** le template de fiche consulté à l’époque, puis la fiche aujourd’hui présente dans [avis.md](../avis.md). L’historique Git montre la création de l’ancienne fiche dans `docs/features/avis-preteurs/avis-preteurs.md`, puis son déplacement vers le chemin actuel.

## Messages utilisateur exacts retrouvés

Les messages suivants sont recopiés tels qu’ils figurent dans les tours de la session locale, y compris les fautes de frappe. Les réponses aux questions de cadrage sont conservées ici car elles déterminent le périmètre.

### Tour 0 — 2026-12-18 17:41:03 UTC

```text
Je souhaite cadrer une nouvelle fonctionnalité pour GearShare.

Voici l'intuition de départ :

> Lors d'une enquête auprès des utilisateurs de GearShare, six utilisateurs sur dix disent hésiter à emprunter du matériel à quelqu'un qu'ils ne connaissent pas. Plusieurs prêteurs regrettent de ne pas pouvoir « se faire une réputation ».
Utilise ton skill de cadrage fonctionnel pour m'aider à transformer cette intuition en une fiche feature exploitable par un développeur.

Commence par explorer le problème et pose-moi tes questions progressivement. Ne propose pas immédiatement une solution technique : je veux d'abord clarifier les utilisateurs concernés, leurs besoins, les situations rencontrées et les résultats attendus.
```

### Tour 1 — 2026-12-18 17:53:20 UTC

```text
Un étudiant souhaite emprunter du matériel coûteux à un autre étudiant qu'il ne connaît pas. Il hésite car il ne sait pas si le prêteur est fiable, s'il entretient correctement son matériel et s'il respectera les conditions du prêt. Il craint également les désaccords en cas de dégradation. Faute d'informations sur les expériences précédentes des autres utilisateurs, il préfère finalement renoncer à l'emprunt ou chercher ailleurs.
```

### Tour 2 — 2026-12-18 17:57:29 UTC

```text
C'est surtout une crainte liée au manque de repères : un prêteur a peur que son matériel soit dégradé et souhaite savoir si l'emprunteur est fiable avant de lui confier son équipement. Je veux que la fonctionnalité réponde à ce besoin de confiance.
```

### Tour 3 — 2026-12-18 18:07:09 UTC

```text
L respect des dates est le problème le plus récurrent. Le soin du matériel est aussi important et peut être évalué par d'autres personnes qui ont emprunté précédemment cet objet
```

### Tour 4 — 2026-12-18 18:10:05 UTC

```text
Elles peuvent témoigner de l'état des objets prétés par l'emprunteur, de la ponctualité et de la qualité de l'échane par exemple. L'avis de l'emprunteur sur le prêteur doit être simple et rapide à renseigner
```

### Tour 5 — 2026-12-18 18:11:00 UTC

```text
Oui l'avis doit être seuelemnt sur le preteur pour le moment
```

### Tour 6 — 2026-12-18 18:12:09 UTC

```text
Je me suis trompée, l'avis doit être exprimée seulement par l'emprunteur sur le prêteur pour rassurer l'emprunteur
```

### Tour 7 — 2026-12-18 18:14:52 UTC

```text
Je veux que l'emprunteur témoigne globalement de comment s'est passé cette expérience avec le prêteur. Une fois que le prêteur à récupérer son objet, l'emprunteur doit pouvoir exprimer son avis sur le preteur en laissant par exemple un commentaire et une note.
```

### Tour 8 — 2026-12-18 18:16:48 UTC

```text
Il doit pouvoir consulter à tout moment les commentaires et notes des précendent emprunter, si un emprunt n'est pas cloturé par le prêteur, alors, il n'y a pas encore d'avis. Il ne doit avoir qu'un seul avis par réservation, par l'emprunteur uniquement, non modifiable
```

### Tour 9 — 2026-12-18 18:17:24 UTC

```text
Je souhaite une note entière de 1 à 5 et un commentaire optionnel
```

### Tour 10 — 2026-12-18 18:20:22 UTC

```text
Seulement les personnes connectées doivent pouvoir voir les avis, et l'emprunteur doit être identifiable
```

### Tour 11 — 2026-12-18 18:23:16 UTC

```text
si la réservation est annulée, l'emprunteur ne doit pas pouvoir donner d'avis, en revanche si le matériel est rendu abimé ou qu'il y a un désaccord, l'emprunteur doit pouvoir donner son avis.
```

### Tour 12 — 2026-12-18 18:24:32 UTC

```text
Il doit y avoir une note moyenne et le nombre d'avis.  
```

### Tour 13 — 2026-12-18 18:25:21 UTC

```text
Le signalement et la modération sont pour le moment hors périmètre
```

### Tour 14 — 2026-12-18 18:25:53 UTC

```text
Il doit rester visible sans possibilité de modification ni suppression
```

### Tour 15 — 2026-12-18 18:26:21 UTC

```text
Il doit voir qu'il n'y a pas encore d'avis
```

### Tour 16 — 2026-12-18 18:26:58 UTC

```text
Je veux voir s'il y a d'avantage d'emprunt réalisés
```

### Tour 17 — 2026-12-18 18:27:39 UTC

```text
Je veuc compter t les prêts effectivement effectués puis clôturés
```

### Tour 18 — 2026-12-18 18:28:12 UTC

```text
Je veux uniquement voire les avis rédigés par les emprunteurs
```

### Tour 19 — 2026-12-18 18:33:34 UTC

```text
Il faut noter que cloturer un prêt est réserver au propriétaire du matériel, et seulement pour une réservation active. Un utilisateur ne peut pas donner d'avis s'il n'est pas l'empunteur, si le prêt est non terminer, il ne peut pas donne d'avis en double ou de notes hors bornes ou sur des réservations non existantes.  
```

### Tour 20 — 2026-12-18 18:42:32 UTC

```text
note aussi qu'aucune route ne  permet aujourd'hui de terminer une réservation. Complète la fiche avec le template fiche feature
```

### Tour 21 — 2026-12-18 18:45:20 UTC

```text
Finalise maintenant la fiche feature à partir de notre échange.

- Rédige les trois user stories : clôturer un prêt, laisser un avis, consulter la réputation.
- Détaille les critères d'acceptation, y compris les cas de refus.
- Intègre les décisions MVP que je t'ai données.
- Ajoute comme prérequis l'absence actuelle de route permettant de clôturer une réservation.
- Complète la section « Options et compromis » avec les décisions et leurs justifications.
- Ajoute le hors périmètre demandé.
- Intègre la checklist de validation et indique les points restant à vérifier.
Ne commence pas l'implémentation. Présente-moi la fiche complète pour relecture.
```

### Tour 22 — 2026-12-18 19:53:24 UTC

```text
J'ai relu la fiche et je souhaite prioriser la confiance des emprunteurs envers les prêteurs.

Corrige la fiche existante en conséquence :

- Le problème doit porter sur le manque de repères des emprunteurs concernant les prêteurs.
- Les avis sont déposés par les emprunteurs et évaluent les prêteurs.
- Conserve les trois user stories : clôture, dépôt d'avis, consultation de la réputation.
- Intègre les critères d'acceptation et les décisions MVP validées.
- Ajoute l'absence actuelle de route de clôture comme prérequis technique.
- Conserve les éléments déjà corrects et ne commence aucune implémentation.
Laisse le statut en brouillon pour que je puisse effectuer une dernière relecture.
```

### Tour 23 — 2026-12-18 20:02:45 UTC

```text
tu peux passer la ficher au statut validée et l'enregistrer
```

### Tour 24 — 2026-12-18 20:35:34 UTC

```text
modifie la fiche en répondant au questions ouvertes dans options et compromis - Où les avis seront-ils consultables : profil du prêteur ou fiche de l’objet ?
- Quelle information affichée rendra l’emprunteur identifiable ?
- Quelle longueur maximale et quelles règles de format appliquer au commentaire ?
- Quelle précision ou règle d’arrondi appliquer à la note moyenne ?
- Que deviennent les avis si le compte de l’auteur, le prêteur, l’objet ou la réservation est supprimé ?
- Sur quelle période comparer le nombre de prêts terminés et clôturés, et quelle période de référence utiliser ?
```

### Tour 25 — 2026-12-18 20:38:45 UTC

```text
modifie la fiche en répondant au questions ouvertes dans options et compromis - Où les avis seront-ils consultables : profil du prêteur ou fiche de l’objet ? fiche de l'objet
- Quelle information affichée rendra l’emprunteur identifiable ? son nom et son prénom et son adresse mail
- Quelle longueur maximale et quelles règles de format appliquer au commentaire ? texte de maximum 50 mots
- Quelle précision ou règle d’arrondi appliquer à la note moyenne ? tous les 0.5 unité
- Que deviennent les avis si le compte de l’auteur, le prêteur, l’objet ou la réservation est supprimé ? les avis douivent être conservés
- Sur quelle période comparer le nombre de prêts terminés et clôturés, et quelle période de référence utiliser ? sur 6 mois
```

## Réponses Copilot importantes

Les réponses ci-dessous sont celles conservées dans la même session; les passages cités sont verbatim.

- Après le premier message, Copilot a demandé : « Pour commencer, peux-tu me décrire une situation concrète — récente ou typique — où un étudiant hésite à emprunter du matériel à quelqu’un qu’il ne connaît pas ? Qu’est-ce qui le fait hésiter, et qu’est-ce qu’il fait finalement ? »
- Après la première formulation contradictoire sur le bénéficiaire de l’avis, Copilot a relevé l’ambiguïté et demandé quel besoin prioriser. L’utilisateur l’a corrigée au tour 6 : seul l’emprunteur évalue le prêteur.
- Après le tour 18, Copilot a résumé le MVP : avis unique après clôture, note 1–5, commentaire facultatif, visibilité connectée, identité, moyenne/nombre et modération hors périmètre. L’utilisateur a ensuite ajouté les contrôles d’éligibilité au tour 19.
- Au tour 20, Copilot a vérifié le template et les réservations existantes, puis signalé que `terminee` existait mais qu’aucune route ne clôturait une réservation. Il a aussi précisé que les outils de cette session ne pouvaient pas enregistrer le fichier.
- Au tour 21, Copilot a rendu une fiche complète en réponse. Le contenu fonctionnel final est conservé dans [avis.md](../avis.md), et n’est pas recopié ici.
- Le tour 23 demande l’enregistrement après validation; la réponse Copilot indique encore que la session ne pouvait pas écrire dans le dépôt. La fiche a ensuite été matérialisée dans Git, voir la [chronologie](../chronologie-developpement.md).

## Corrections humaines et résultat

Les corrections importantes sont traçables aux tours 6, 19, 22, 23 et 25. Le tour 25 choisissait encore l’adresse e-mail et un arrondi par demi-point; ces choix ne sont pas les décisions finales. La session de planification suivante tranche explicitement pour `display_name` sans e-mail et une décimale, puis la fiche existante les reflète.

**Résultat final :** fiche marquée « validée », trois user stories, AC-01.1 à AC-03.4, mesure des prêts clôturés et conservation des avis. Voir la fiche existante [avis.md](../avis.md); elle reste la source fonctionnelle, non une transcription du prompt.

**Prompt original non retrouvé :** l’éventuel prompt d’invocation d’un sous-agent de spécification distinct. L’historique accessible prouve la conversation de cadrage principale, pas un sous-agent séparé.
