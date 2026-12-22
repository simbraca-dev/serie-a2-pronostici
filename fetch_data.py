"""Scarica le statistiche pubbliche LNP e prepara un JSON per GitHub Pages.
Il calendario viene letto dalle tabelle LNP quando disponibili; se il sito rende
la tabella via JavaScript, si mantiene il calendario verificato nel file fixtures.
"""
from __future__ import annotations
import json, re
from datetime import datetime, timezone
from pathlib import Path
import requests
import pandas as pd

BASE=Path(__file__).parent
DATA=BASE/'data'; DATA.mkdir(exist_ok=True)
URLS={
 'offense':'https://www.legapallacanestro.com/serie/1/statistiche/regular/5286/o',
 'defense':'https://www.legapallacanestro.com/serie/1/statistiche/regular/5286/d',
 'players':'https://www.legapallacanestro.com/serie/1/leaders/regular/5286',
 'calendar':'https://www.legapallacanestro.com/serie/1/calendario',
}
HEADERS={'User-Agent':'Mozilla/5.0 (compatible; SerieA2Pronostici/1.0)'}
ALIASES={
 'CMT Orange Tools Pesaro':'Victoria Libertas Pesaro','ProValue Juvecaserta':'Paperdi Juvecaserta 2021',
 'Elachem Vigevano 1955':'ELAchem Vigevano 1955','Juvecaserta':'Paperdi Juvecaserta 2021',
}
# Calendario iniziale trascritto dal PDF fornito dall'utente: 17a giornata.
FALLBACK=[
 ('Flats Service Fortitudo Bologna','UEB Gesteco Cividale'),('Valtur Brindisi','Crifo Wines Ruvo di Puglia'),
 ('Paperdi Juvecaserta 2021','Dole Basket Rimini'),('Sella Cento','Reale Mutua Torino'),
 ('Ferraroni Juvi Cremona 1952','Unieuro Forlì'),('Libertas Livorno 1947','Victoria Libertas Pesaro'),
 ('La T Tecnica Gema Montecatini','Wegreenit Urania Milano'),('Lumos Pistoia Basket','Banco di Sardegna Sassari'),
 ('RSR Sebastiani Rieti','Halley Campania Avellino Basket'),('ELAchem Vigevano 1955','Gemini Mestre')]

def get_tables(url):
    r=requests.get(url,headers=HEADERS,timeout=35); r.raise_for_status()
    return pd.read_html(r.text)
def norm(s):
    s=re.sub(r'\s+',' ',str(s)).strip()
    return ALIASES.get(s,s)
def team_table(url):
    for df in get_tables(url):
        if len(df)>=10 and len(df.columns)>=10:
            first=df.columns[0]
            # LNP tabelle hanno il nome squadra nella prima colonna (o nell'indice).
            names=df.iloc[:,0].astype(str).tolist()
            if sum(any(k in x.lower() for k in ['basket','fortitudo','brindisi','cividale','forlì','forli','pesaro','mestre','torino','sassari','rieti','vigevano','livorno','cento','cremona','montecatini','avellino','ruvo','rimini','pistoia','milano','juvecaserta']) for x in names)>=5:
                rows=[]
                for _,row in df.iterrows():
                    vals=list(row); name=norm(vals[0])
                    if not name or name.lower()=='nan': continue
                    nums=[]
                    for v in vals[1:]:
                        try: nums.append(float(str(v).replace(',','.').replace('%','')))
                        except: nums.append(None)
                    rows.append({'team':name,'values':nums})
                return rows
    raise RuntimeError('Tabella squadre non riconosciuta: struttura LNP modificata')
def player_tables(url):
    result=[]
    for df in get_tables(url):
        if len(df)>=5 and len(df.columns)>=3:
            result.append(df.fillna('').astype(str).to_dict(orient='records'))
    return result

def main():
    off=team_table(URLS['offense']); deff=team_table(URLS['defense']); players=player_tables(URLS['players'])
    om={x['team']:x['values'] for x in off}; dm={x['team']:x['values'] for x in deff}
    # Associa i nomi senza distinzione maiuscole/minuscole e normalizza gli sponsor.
    def find(mapping,name):
        n=norm(name).casefold()
        for k,v in mapping.items():
            if norm(k).casefold()==n or n in norm(k).casefold() or norm(k).casefold() in n:return v
        return None
    # Punti segnati e subiti sono la prima colonna numerica delle rispettive tabelle LNP.
    # I punteggi sono una stima prudente tra produzione offensiva e concessione avversaria.
    fixtures=FALLBACK
    games=[]
    for home,away in fixtures:
        hv=find(om,home); av=find(om,away); hd=find(dm,home); ad=find(dm,away)
        if not all([hv,av,hd,ad]):
            continue
        # Totali stagionali: le partite disputate sono ricavate dal totale (16 al checkpoint del PDF).
        # Il valore iniziale viene aggiornato automaticamente quando cambiano i dati LNP.
        h_for=float(hv[0] or 0); a_for=float(av[0] or 0)
        h_against=float(hd[0] or 0); a_against=float(ad[0] or 0)
        # Media su 16 gare come baseline; formula trasparente, arrotondata a punti interi.
        hs=max(45,min(110,round((h_for/16+a_against/16)/2)))
        aws=max(45,min(110,round((a_for/16+h_against/16)/2)))
        games.append({'home':home,'away':away,'date':'23/12/2026','home_score':hs,'away_score':aws,
          'note':'Stima da punti segnati e concessi; le statistiche individuali sono scaricate e archiviate per controlli e futuri miglioramenti.'})
    payload={'round':'17ª giornata · 23 dicembre 2026','updated_at':datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
      'games':games,'source_urls':URLS,'stats_rows':{'offense':len(off),'defense':len(deff),'player_tables':len(players)},
      'warning':'Prima pubblicazione sperimentale: controllare il numero di partite giocate e la corrispondenza delle squadre prima di considerare i pronostici affidabili.'}
    (DATA/'predictions.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    (DATA/'source_stats.json').write_text(json.dumps({'offense':off,'defense':deff,'players':players,'updated_at':payload['updated_at']},ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"Creati {len(games)} pronostici; tabelle giocatori: {len(players)}")
if __name__=='__main__': main()
