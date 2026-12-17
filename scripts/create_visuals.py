# -*- coding: utf-8 -*-
"""Génération des graphiques réutilisés dans la note et le PowerPoint."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'sorties'/'figures'; OUT.mkdir(parents=True,exist_ok=True)
R=ROOT/'sorties'/'analyses'
C=ROOT/'sorties'/'reporting'
NAVY='#17324D'; BLUE='#2F6690'; TEAL='#3A9D9A'; GOLD='#E6A23C'; RED='#D96C5F'; GREY='#667788'; LIGHT='#EAF0F4'; WHITE='#FFFFFF'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.titlesize':13,'axes.titleweight':'bold','axes.labelcolor':NAVY,'text.color':NAVY,'axes.edgecolor':'#D7E0E7','xtick.color':GREY,'ytick.color':GREY,'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})

def read(p): return pd.read_csv(p,sep=';',encoding='utf-8-sig')
def finish(name):
    plt.tight_layout()
    plt.savefig(OUT/name,dpi=180,bbox_inches='tight')
    plt.close()

# 1. Transactions mensuelles
m=read(R/'tendance_transactions_mensuelle.csv')
m['mois']=m['mois'].astype(str)
# Le dernier mois est partiel (1er décembre 2026) : on le garde dans les données
# mais on l'exclut du graphique de tendance pour comparer des mois complets.
m=m[m['mois'] < '2026-12'].copy()
fig,ax=plt.subplots(figsize=(9,3.7))
ax.plot(m['mois'],m['transactions'],color=BLUE,linewidth=2.5,marker='o',markersize=3)
ax.fill_between(range(len(m)),m['transactions'].to_numpy(),color=BLUE,alpha=.10)
ax.set_title('Évolution mensuelle des transactions (mois complets)')
ax.set_ylabel('Nombre de transactions'); ax.set_xlabel('Mois de soumission')
ax.tick_params(axis='x',rotation=55,labelsize=7); ax.grid(axis='y',alpha=.22); ax.spines[['top','right','left']].set_visible(False)
finish('01_transactions_mensuelles.png')

# 2. Performance délai cible par service
p=read(R/'performance_service.csv').sort_values('taux_respect_cible_pct')
fig,ax=plt.subplots(figsize=(9,5.1))
cols=[RED if v<25 else TEAL if v>=60 else BLUE for v in p['taux_respect_cible_pct']]
ax.barh(p['nom_service'],p['taux_respect_cible_pct'],color=cols,height=.68)
ax.axvline(38.209607,color=GOLD,linewidth=1.6,linestyle='--',label='Moyenne globale : 38,2 %')
ax.set_xlim(0,100); ax.set_xlabel('Transactions terminées dans le délai cible (%)')
ax.set_title('Respect des délais cibles par service')
ax.grid(axis='x',alpha=.2); ax.spines[['top','right','left']].set_visible(False); ax.legend(frameon=False,loc='lower right')
for i,v in enumerate(p['taux_respect_cible_pct']): ax.text(v+1,i,f'{v:.1f}%',va='center',fontsize=8,color=NAVY)
finish('02_respect_delais_services.png')

# 3. Volumes par canal
c=read(R/'transactions_par_canal.csv').sort_values('transactions',ascending=True)
fig,ax=plt.subplots(figsize=(7.5,3.8))
ax.barh(c['canal'],c['transactions'],color=[TEAL,BLUE,GOLD,NAVY])
ax.set_title('Répartition des transactions par canal')
ax.set_xlabel('Transactions'); ax.grid(axis='x',alpha=.2); ax.spines[['top','right','left']].set_visible(False)
for i,v in enumerate(c['transactions']): ax.text(v+12,i,f'{v:,}'.replace(',',' '),va='center',fontsize=9)
finish('03_transactions_canaux.png')

# 4. Tickets d'assistance par catégorie
k=read(R/'tickets_par_categorie.csv').sort_values('tickets')
fig,ax=plt.subplots(figsize=(8.5,4.3))
ax.barh(k['categorie_harmonisee'],k['tickets'],color=BLUE)
ax.set_title('Principales catégories de tickets')
ax.set_xlabel('Nombre de tickets'); ax.grid(axis='x',alpha=.2); ax.spines[['top','right','left']].set_visible(False)
for i,v in enumerate(k['tickets']): ax.text(v+2,i,str(int(v)),va='center',fontsize=8)
finish('04_tickets_categories.png')

# 5. Satisfaction par région
s=read(R/'satisfaction_par_region.csv').dropna(subset=['region']).sort_values('satisfaction_moyenne')
fig,ax=plt.subplots(figsize=(7.5,3.7))
ax.barh(s['region'],s['satisfaction_moyenne'],color=TEAL)
ax.axvline(3.237329,color=GOLD,linestyle='--',linewidth=1.5,label='Moyenne globale : 3,24/5')
ax.set_xlim(0,5); ax.set_xlabel('Satisfaction moyenne (échelle 1 à 5)')
ax.set_title('Satisfaction déclarée par région')
ax.grid(axis='x',alpha=.2); ax.spines[['top','right','left']].set_visible(False); ax.legend(frameon=False,loc='lower right')
for i,v in enumerate(s['satisfaction_moyenne']): ax.text(v+.04,i,f'{v:.2f}',va='center',fontsize=8)
finish('05_satisfaction_regions.png')

# 6. Connectivité par région et intensité de transactions
r=read(R/'territoires_synthese_region.csv').sort_values('transactions_pour_1000_hab_pondere')
fig,ax1=plt.subplots(figsize=(8.5,4))
xx=np.arange(len(r)); w=.36
ax1.bar(xx-w/2,r['transactions_pour_1000_hab_pondere'],width=w,color=BLUE,label='Transactions / 1 000 habitants')
ax2=ax1.twinx(); ax2.bar(xx+w/2,r['couverture_4g_moyenne_pct'],width=w,color=TEAL,alpha=.85,label='Couverture 4G moyenne')
ax1.set_xticks(xx); ax1.set_xticklabels(r['region']); ax1.set_ylabel('Transactions / 1 000 habitants',color=BLUE); ax2.set_ylabel('Couverture 4G (%)',color=TEAL)
ax1.set_title('Activité transactionnelle et connectivité par région')
ax1.spines[['top']].set_visible(False); ax2.spines[['top']].set_visible(False); ax1.grid(axis='y',alpha=.18)
handles1,labels1=ax1.get_legend_handles_labels(); handles2,labels2=ax2.get_legend_handles_labels()
ax1.legend(handles1+handles2,labels1+labels2,frameon=False,loc='upper left',fontsize=8)
finish('06_connectivite_et_usage_regions.png')

# 7. Performance des canaux de campagne
ca=read(R/'campagnes_par_canal.csv').sort_values('cout_fcfa_par_action')
fig,ax=plt.subplots(figsize=(8.5,4.0))
bars=ax.barh(ca['canal_diffusion'],ca['cout_fcfa_par_action'],color=GOLD)
ax.set_title('Coût par action mesurée selon le canal')
ax.set_xlabel('FCFA par clic ou inscription mesuré')
ax.grid(axis='x',alpha=.2); ax.spines[['top','right','left']].set_visible(False)
for b,v in zip(bars,ca['cout_fcfa_par_action']): ax.text(v+25,b.get_y()+b.get_height()/2,f'{v:,.0f}'.replace(',',' '),va='center',fontsize=8)
finish('07_cout_action_campagnes.png')

# 8. Schéma en constellation simplifié.
fig,ax=plt.subplots(figsize=(11,6)); ax.set_xlim(0,12); ax.set_ylim(0,7); ax.axis('off')
boxes={
'D_SERVICE':(4.5,5.6,3.0,.75,'Dimension','D_SERVICE\n12 services',BLUE),
'D_TERRITOIRE':(.2,3.2,3.0,.8,'Dimension','D_TERRITOIRE\n100 communes',TEAL),
'D_STRUCTURE':(8.8,3.2,3.0,.8,'Dimension','D_STRUCTURE\n50 structures',TEAL),
'F_TRANSACTIONS':(4.5,3.1,3.0,.9,'Fait','F_TRANSACTIONS\n4 198 transactions',NAVY),
'F_TICKETS':(.2,.7,2.8,.85,'Fait','F_TICKETS\n1 450 tickets',NAVY),
'F_ENQUETE':(3.25,.7,2.8,.85,'Fait','F_ENQUÊTE\n1 250 réponses',NAVY),
'F_CAMPAGNES':(6.4,.7,2.8,.85,'Fait','F_CAMPAGNES\n90 campagnes',NAVY),
'F_CONNECT':(9.4,.7,2.6,.85,'Fait','F_CONNECTIVITÉ\n100 mesures',NAVY),
}
for key,(x,y,w,h,typ,label,color) in boxes.items():
    rect=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08,rounding_size=0.12',facecolor=color,edgecolor='none')
    ax.add_patch(rect); ax.text(x+w/2,y+h/2,label,ha='center',va='center',color='white',fontsize=9,fontweight='bold')
# relations dimensions -> faits. Liaisons uniquement conceptuelles aux grains partagés.
relations=[((6,5.6),(6,4.0)),((3.2,3.6),(4.5,3.55)),((1.7,3.2),(1.6,1.55)),((1.7,3.2),(4.65,1.55)),((1.7,3.2),(7.8,1.55)),((1.7,3.2),(10.7,1.55)),((8.8,3.6),(7.5,3.55))]
for a,b in relations:
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=12,color=GREY,linewidth=1.1,connectionstyle='arc3,rad=0.0'))
ax.text(6,6.75,'Modèle analytique en constellation',ha='center',fontsize=15,fontweight='bold',color=NAVY)
ax.text(6,.15,'Les tables de faits restent séparées ; comparaisons entre faits après agrégation au même grain.',ha='center',fontsize=8,color=GREY)
finish('08_schema_constellation.png')
print('Graphiques créés dans',OUT)
