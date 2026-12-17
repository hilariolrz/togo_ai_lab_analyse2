# Analyse de la performance et de l’adoption des services publics numériques au Togo

## 2. Contenu du dépôt

- `data/brut/` : les huit fichiers CSV d’origine, conservés sans modification.
- `scripts/create_visuals.py` : génération des graphiques statiques.
- `notebooks/` : trois notebooks commentés pour comprendre, exécuter et contrôler le travail.
- `sorties/qualite/` : inventaire, profilage, dictionnaire des champs, doublons, quarantaine, contrôles et journal des transformations.
- `sorties/donnees_propres/` : huit tables préparées au grain source.
- `sorties/reporting/` : tables de faits enrichies et dictionnaire/résultats des KPI.
- `sorties/analyses/` : agrégats et analyses détaillées.
- `sorties/figures/` : graphiques utilisés dans la note et le PowerPoint.
- `app.py` : dashboard interactif Streamlit en cinq vues.
- `docs/note_synthese_analytique.docx` : note de synthèse de cinq pages.
- `presentation/presentation_restitution_decideurs.pptx` : restitution de sept diapositives, dont une page de titre et six diapositives de contenu.

## 3. Environnement et installation

Environnement prévu : Python 3.10 ou plus récent. Sous Windows, ouvrir un terminal dans le dossier du projet :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si PowerShell bloque l’activation, utiliser directement `.venv\Scripts\python.exe` pour les commandes Python, ou activer l’environnement depuis `cmd` avec `.venv\Scripts\activate.bat`.

## 4. Reproduire les résultats

Depuis la racine du projet, exécuter dans cet ordre :

```powershell
python scripts/run_analysis.py
python scripts/create_visuals.py
python scripts/build_deliverables.py
```

Le premier script régénère les sorties à partir de `data/brut/`. Les deux autres reconstruisent les figures, la note de synthèse et le PowerPoint. Les fichiers bruts ne sont jamais écrasés.

Les notebooks peuvent ensuite être ouverts dans Jupyter. Ils reprennent le fil de l’analyse et montrent les contrôles principaux. Le notebook `02_preparation_modele.ipynb` relance le pipeline complet.

## 5. Lancer le tableau de bord

Après l’installation des dépendances et l’exécution du pipeline :

```powershell
streamlit run app.py
```

Ou double-cliquer sur `lancer_dashboard.bat` après installation. Le dashboard comprend :

1. Vue exécutive ;
2. Adoption et transactions ;
3. Qualité de service ;
4. Expérience et territoires ;
5. Sensibilisation.

Les filtres de période, région et service s’appliquent aux tables qui possèdent les champs correspondants. Les périmètres qui ne sont pas directement comparables restent explicitement signalés.

## 6. Principales décisions méthodologiques

- Lecture des CSV avec séparateur `;`, encodage `utf-8-sig` et import initial des champs en texte.
- Conversion des dates au format ISO strict `AAAA-MM-JJ` ; aucune option `dayfirst=True`.
- Suppression des doublons strictement identiques ; mise en quarantaine de toutes les lignes concernées lorsqu’une clé métier répétée est ambiguë.
- Conservation des valeurs manquantes lorsqu’aucune imputation défendable n’est possible.
- Jointures de dimensions avec contrôle `many_to_one` ou `one_to_one` ; agrégation préalable des faits avant comparaison territoriale.
- Les KPI de taux sont recalculés à partir des composantes agrégées, et non par moyenne simple de pourcentages.
- Les mesures de campagnes utilisent les sommes des composantes et leurs populations éligibles explicites.
- Les délais de tickets sont recalculés depuis les dates. Le champ source `delai_resolution_heures` ne concorde pas avec son nom et son unité reste à confirmer.
- Les associations statistiques sont descriptives et ne démontrent pas de causalité.

Voir `docs/note_methodologique.md` et `docs/schema_et_relations.md` pour les détails.

## 7. Résultats clés (données du test)

- 4 198 transactions conservées et 2 006 identifiants usagers distincts.
- 65,6 % des transactions sont terminées.
- 38,2 % des transactions terminées évaluables respectent le délai cible.
- 1 450 tickets : 63,0 % sont marqués « Résolu » ; délai médian de clôture calculé de 21 jours pour les tickets résolus éligibles à la date de référence du 16/12/2026.
- Satisfaction moyenne : 3,24/5 sur 1 243 notes valides.
- 90 campagnes : 23,1 interactions pour 100 expositions positives éligibles ; 2 548 FCFA par clic/inscription mesuré sur les campagnes ayant budget et actions positives.

Les définitions indicatives des champs sources sont dans `sorties/qualite/dictionnaire_donnees.csv`. Les effectifs, numérateurs, dénominateurs, champs sources et limites des KPI sont dans `sorties/reporting/kpi_resultats_globaux.csv` et `sorties/reporting/dictionnaire_kpi.csv`.

## 8. Limites et pistes pour une version de production

Il manque notamment un dénominateur fiable des usagers éligibles, un identifiant commun transaction-ticket, une attribution campagne-transaction, une définition métier stabilisée de la commune de référence et une unité confirmée pour les délais d’assistance. Les années de connectivité sont hétérogènes. L’enquête ne fournit pas de plan d’échantillonnage permettant de garantir sa représentativité.

Avant un déploiement réel, il faudrait valider les définitions avec les équipes métier, documenter la gouvernance des référentiels et faire homologuer les KPI par les responsables opérationnels.

## 9. Organisation et temps de travail indicatif

Le périmètre correspond à un travail concentré d’environ 38 heures : cadrage/inventaire, EDA, nettoyage, modèle, KPI/analyses, dashboard, restitution et contrôles finaux. Le projet privilégie un pipeline traçable et un nombre limité de vues utiles plutôt que des fonctionnalités avancées sans valeur métier démontrée.
