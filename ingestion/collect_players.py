#%%
import requests
import json
import time
import os
from unidecode import unidecode
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("API_KEY")

#%%

def normalize_text(text):
    text = unidecode(text)
    text = text.replace("-", "")
    text = text.replace(" ", "")
    text = text.upper()
    return text

#%%

def get_players_by_elo_below_master(api_key: str, leagues = ["DIAMOND", "EMERALD", "PLATINUM", "GOLD", "SILVER", "BRONZE", "IRON"], divisions = ["I", "II", "III", "IV"]) -> None:
    elos = {
    "DIAMANTE" : "DIAMOND", "DIAMOND" : "DIAMOND" ,       
    "ESMERALDA" : "EMERALD", "EMERALD" : "EMERALD",
    "PLATINA":"PLATINUM", "PLATINUM":"PLATINUM",
    "OURO" : "GOLD", "GOLD" : "GOLD",
    "PRATA" : "SILVER", "SILVER" : "SILVER",
    "BRONZE" : "BRONZE",
    "FERRO" : "IRON", "IRON" : "IRON"
    }
    if isinstance(leagues, str):
        leagues = normalize_text(leagues)
        leagues = elos.get(leagues)
        leagues = [leagues]
    if isinstance(leagues, list):

        leagues = [elos.get(normalize_text(league)) for league in leagues]
        horario_inicial = datetime.now()
        print(f"Coleta iniciada as {horario_inicial}")
        BASE = Path().absolute().parent
        for league in leagues:    
            for division in divisions:

                all_players = []
                page = 1

                while True:
                    url = f"https://br1.api.riotgames.com/lol/league/v4/entries/RANKED_SOLO_5x5/{league}/{division}?page={page}&api_key={api_key}"
                    resp = requests.get(url=url)

                    if resp.status_code == 200:
                        data = resp.json()
                        
                        if not data:
                            break
                        else:
                            all_players.extend(data)
                            print(f"Os dados do elo {league} {division} foram coletados com sucesso, pagina {page}")
                            page +=1   

                    elif resp.status_code == 429:
                        print(f"Limite de requisições atingido, aguardando 60 segundos.")
                        time.sleep(60)

                    elif resp.status_code == 400:
                        raise ValueError(f"O link {url} não foi encontrado.")

                path = Path(f"{BASE}/data/players_by_elo/{league}/players_{league}_{division}.json")
                path.parent.mkdir(parents=True, exist_ok=True)

                with open(path, mode="w") as f:
                    json.dump(all_players, fp=f, indent=4)

        horario_final = datetime.now()
        print(f"Coleta finalizada as {horario_final}")
        print(f"Duração total da coleta: {horario_final - horario_inicial}")
        return None
    else:
        raise ValueError(f"o tipo do dado passado como parametro de league é {type(leagues)}, o parâmetro deve ser do tipo string ou list.")


def get_players_by_elo_high_elo(api_key: str, leagues = ["MASTER", "GRANDMASTER", "CHALLENGER"]) -> None:
    
    horario_inicial = datetime.now()
    print(f"Coleta iniciada as {horario_inicial}")
    BASE = Path().absolute().parent

    elos = {
        "MESTRE" : "MASTER","MASTER" : "MASTER",
        "GRAOMESTRE" : "GRANDMASTER","GRANDMASTER" : "GRANDMASTER",
        "DESAFIANTE" : "CHALLENGER","CHALLENGER" : "CHALLENGER"}
    
    endpoints = {"MASTER": f"https://br1.api.riotgames.com/lol/league/v4/masterleagues/by-queue/RANKED_SOLO_5x5?api_key={api_key}",
                 "GRANDMASTER" : f"https://br1.api.riotgames.com/lol/league/v4/grandmasterleagues/by-queue/RANKED_SOLO_5x5?api_key={api_key}",
                 "CHALLENGER" : f"https://br1.api.riotgames.com/lol/league/v4/challengerleagues/by-queue/RANKED_SOLO_5x5?api_key={api_key}"}
    
    normalized_leagues = []

    if isinstance(leagues, str):
        leagues = [leagues]

    if isinstance(leagues, list):
        for league in leagues:
            normalized = elos.get(normalize_text(league))
            if not normalized:
                raise ValueError(f"O elo {league} não foi encontrado. Tente com os elos master, grandmaster ou challenger.")
            normalized_leagues.append(normalized)

        leagues = normalized_leagues    


        for league in leagues:
    
            path = Path(f"{BASE}/data/players_by_elo/{league}/players_{league}.json")
            
            while True:
                resp = requests.get(url=endpoints[league])

                if resp.status_code == 200:
                    data = resp.json()
                    
                    if not data:
                        print(f"Nenhum dado encontrado para o elo {league}.")
                        continue
                    else:
                        path.parent.mkdir(parents=True, exist_ok=True)

                        with open(path, mode="w") as f:
                            json.dump(data, fp=f, indent=4)
                        print(f"\nDados do elo {league} coletados com sucesso e salvos na pasta {path}.")
                    break
                elif resp.status_code == 429:
                    print(f"Limite de requisições atingido, aguardando 60 segundos.")
                    time.sleep(60)


        horario_final = datetime.now()
        print(f"\nColetas realizadas com sucesso às {horario_final}.")
        print(f"\nDuração total da coleta: {horario_final - horario_inicial}")
        return None    
            
    else:
        raise ValueError("Parâmetro de elo passado incorretamente, escolha entre master, grandmaster ou challenger.") 

#%%

get_players_by_elo_high_elo(api_key=api_key, leagues="mestre")
