# Note méthodologique

## 1. Import et audit

Les huit CSV sont importés avec le séparateur point-virgule et l’encodage UTF-8 avec BOM. Les colonnes sont initialement lues en texte afin de conserver les formats bruts et d’éviter une inférence de type non maîtrisée. Les espaces superflus sont nettoyés dans la copie de travail. L’inventaire décrit le nombre de lignes/colonnes, le grain, les clés candidates, la période et les doublons exacts. Le profilage variable par variable fournit les valeurs distinctes, taux de valeurs manquantes et statistiques descriptives des champs numériques.

## 2. Doublons et identifiants

Les doublons strictement identiques sont retirés de la table préparée et consignés dans les fichiers `doublons_exacts_*.csv`. Les clés métier répétées dont les lignes ne sont pas identiques sont mises en quarantaine dans leur totalité. Pour les transactions, 16 copies exactes sont retirées, puis les quatre lignes portant deux identifiants de transaction ambigus sont mises en quarantaine. Le résultat de 4 198 transactions n’est donc pas obtenu en choisissant arbitrairement une version.

## 3. Dates et types

Les dates sont analysées avec le format strict `%Y-%m-%d`. Le format source est ISO `AAAA-MM-JJ`; il ne faut pas utiliser `dayfirst=True`. Une date non conforme est laissée manquante dans la copie de travail et inscrite au journal. Les variables numériques sont converties explicitement ; les valeurs impossibles à convertir deviennent manquantes, sans modifier les CSV d’origine.

## 4. Valeurs manquantes et valeurs hors règle

Aucune imputation globale n’est appliquée. Les valeurs manquantes de commune, de montant, de budget, de délai ou de connectivité restent manquantes lorsque le fichier ne permet pas de les reconstruire. Les notes hors échelle sont exclues du calcul de la moyenne concernée, après contrôle de leur plage admissible. Les délais de traitement négatifs sont neutralisés pour le calcul des indicateurs de délai, mais les enregistrements restent conservés pour les autres analyses. Les portées de campagne négatives sont exclues des ratios de portée.

## 5. Unités de délai d’assistance

Le champ `delai_resolution_heures` est annoncé en heures. Toutefois, il est presque parfaitement corrélé à la durée de calendrier en jours calculée entre ouverture et clôture (corrélation environ 0,992) et son ordre de grandeur est proche de cette différence en jours. Il n’est donc pas interprété comme un nombre d’heures dans les KPI. Le délai est recalculé à partir des dates ISO et exprimé en jours calendaires. Cette anomalie doit être confirmée par le propriétaire métier avant usage opérationnel.

## 6. KPI et règles de calcul

Treize KPI sont documentés, dépassant le minimum de huit demandé. Le dictionnaire fournit l’objectif, la formule, les champs, le périmètre, l’unité, le niveau de détail et les limites. Pour les taux, les numérateurs et dénominateurs sont agrégés sur le même périmètre. Les moyennes de notes sont pondérées implicitement par le nombre de réponses valides (somme des notes / nombre de notes valides). Le coût par action est calculé comme somme des budgets des campagnes éligibles divisée par somme des clics/inscriptions des mêmes campagnes.

## 7. Analyses statistiques

Les comparaisons de satisfaction utilisent un test de Kruskal-Wallis comme test exploratoire non paramétrique. Une p-value faible signale une différence de distribution entre au moins deux groupes, sans préciser les paires responsables et sans prouver une causalité. Les corrélations de Spearman entre mesures territoriales et intensité transactionnelle sont des associations bivariées ; les années de connectivité sont hétérogènes et d’autres facteurs explicatifs ne sont pas disponibles.

## 8. Date de référence et périodes incomplètes

La date de référence pour apprécier les clôtures futures est fixée au 16 décembre 2026 (date de l’exercice). Dix-sept tickets marqués Résolu ont une date de clôture postérieure à cette date et ne sont pas utilisés pour calculer le délai médian à la date de référence. Les transactions vont jusqu’au 1er décembre 2026 ; décembre est partiel et exclu du graphique qui compare les mois complets, mais reste inclus dans les volumes globaux.

## 9. Traçabilité

Les tables brutes sont préservées dans `data/brut/`. Le journal des transformations, les contrôles, les profils, les quarantaines et les résultats sont générés par `scripts/run_analysis.py`. Les scripts de visualisation et de publication sont séparés du pipeline de calcul afin de pouvoir reconstruire les supports sans modifier les étapes de préparation.
