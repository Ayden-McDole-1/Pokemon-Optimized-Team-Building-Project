import numpy as np
import pandas as pd
import gurobipy as gp
from gurobipy import GRB

df = pd.read_csv(r"C:\Users\abmcd\OneDrive\Desktop\Career Stuff\Pokemon Project\Pokemon_Ruby_Types.csv")

pokemon_types = {}
pokemon_totals = dict(zip(df["Pokemon"], df["Total"]))

for _, row in df.iterrows():
    types = []

    for t in [row["Type1"], row["Type2"]]:
        if pd.notna(t) and str(t).strip() != "":
            types.append(str(t).strip())

    pokemon_types[row["Pokemon"]] = types



types = [
    "Normal","Fire","Water","Electric","Grass","Ice",
    "Fighting","Poison","Ground","Flying","Psychic",
    "Bug","Rock","Ghost","Dragon","Dark","Steel"
]

type_chart = {}

# Initialize all matchups as neutral
for atk in types:
    for defe in types:
        type_chart[(atk, defe)] = 1.0


def multiplier(attacking_type, defending_types):

    mult = 1

    for d in defending_types:
        mult *= type_chart[(attacking_type, d)]

    return mult

super_effective = {
    "Fire": ["Grass","Ice","Bug","Steel"],
    "Water": ["Fire","Ground","Rock"],
    "Electric": ["Water","Flying"],
    "Grass": ["Water","Ground","Rock"],
    "Ice": ["Grass","Ground","Flying","Dragon"],
    "Fighting": ["Normal","Ice","Rock","Dark","Steel"],
    "Poison": ["Grass"],
    "Ground": ["Fire","Electric","Poison","Rock","Steel"],
    "Flying": ["Grass","Fighting","Bug"],
    "Psychic": ["Fighting","Poison"],
    "Bug": ["Grass","Psychic","Dark"],
    "Rock": ["Fire","Ice","Flying","Bug"],
    "Ghost": ["Ghost","Psychic"],
    "Dragon": ["Dragon"],
    "Dark": ["Ghost","Psychic"],
    "Steel": ["Ice","Rock"]
}

for atk, defenders in super_effective.items():
    for d in defenders:
        type_chart[(atk,d)] = 2.0

not_effective = {
    "Normal":["Rock","Steel"],
    "Fire":["Fire","Water","Rock","Dragon"],
    "Water":["Water","Grass","Dragon"],
    "Electric":["Electric","Grass","Dragon"],
    "Grass":["Fire","Grass","Poison","Flying","Bug","Dragon","Steel"],
    "Ice":["Fire","Water","Ice","Steel"],
    "Fighting":["Poison","Flying","Psychic","Bug"],
    "Poison":["Poison","Ground","Rock","Ghost"],
    "Ground":["Grass","Bug"],
    "Flying":["Electric","Rock","Steel"],
    "Psychic":["Psychic","Steel"],
    "Bug":["Fire","Fighting","Poison","Flying","Ghost","Steel"],
    "Rock":["Fighting","Ground","Steel"],
    "Ghost":["Dark","Steel"],
    "Dragon":["Steel"],
    "Dark":["Fighting","Dark","Steel"],
    "Steel":["Fire","Water","Electric","Steel"]
}

for atk, defenders in not_effective.items():
    for d in defenders:
        type_chart[(atk,d)] = 0.5
        
immune = {
    "Normal":["Ghost"],
    "Electric":["Ground"],
    "Fighting":["Ghost"],
    "Poison":["Steel"],
    "Ground":["Flying"],
    "Psychic":["Dark"],
    "Ghost":["Normal"]
}

for atk, defenders in immune.items():
    for d in defenders:
        type_chart[(atk,d)] = 0.0

def covers(attacker, defender):

    atk_types = pokemon_types[attacker]
    def_types = pokemon_types[defender]

    for atk_type in atk_types:

        if multiplier(atk_type, def_types) > 1:
            return 1

    return 0

pokemon = list(pokemon_types.keys())
pokemon.remove("Sableye")

coverage = {}

for i in pokemon:
    for j in pokemon:

        coverage[(i,j)] = covers(i,j)

## Coverage(i,j) is the coverage data from our model
#Now building gurobi model
model = gp.Model()
#Add in binary variables for each pokemon
x={}
for p in pokemon:
    x[p] = model.addVar(vtype = GRB.BINARY, name = f"x_{p}")
    
#Add in Constraints
for d in pokemon:
    model.addConstr(sum(coverage[(p,d)]*x[p] for p in pokemon) >= 1, name = f"Coverage against {d}")
    
model.addConstr(sum(x[p] for p in pokemon) == 6, name = "6 Pokemon per team")
model.addConstr(x["Treecko"] + x["Grovyle"] + x["Sceptile"] + x["Torchic"] + x["Combusken"] + x["Blaziken"] + x["Mudkip"] + x["Marshtomp"] + x["Swampert"] <= 1, name = "One starter at most")

#Add in Constraints for certain pokemon to be on team
model.addConstr(x["Blaziken"] == 1)
model.addConstr(x["Aggron"] == 1)
model.addConstr(x["Manectric"] == 1)
model.addConstr(x["Sharpedo"] == 1)
#model.addConstr(x["Swampert"] == 1)
##model.addConstr(x["Raichu"] == 1)
#model.addConstr(x["Shiftry"] == 0)
#model.addConstr(x["Machamp"] == 0)
model.addConstr(x["Groudon"] == 0)
model.addConstr(x["Kyogre"] == 0)
model.addConstr(x["Latios"] == 0)
model.addConstr(x["Latias"] == 0)
model.addConstr(x["Deoxys_Normal"] == 0)
model.addConstr(x["Deoxys_Attack"] == 0)
model.addConstr(x["Deoxys_Defense"] == 0)
model.addConstr(x["Deoxys_Speed"] == 0)
model.addConstr(x["Regirock"] == 0)
model.addConstr(x["Rayquaza"] == 0)
model.addConstr(x["Jirachi"] == 0)


#Add in objective
model.setObjective(sum(pokemon_totals[p]*x[p] for p in pokemon), GRB.MAXIMIZE)


#Solve model
model.update()
model.optimize()

#Print output
if model.Status == GRB.OPTIMAL:
    for p in pokemon:
        if x[p].X > 0.5:
            print(f"{p} is on team")
    covered = set()
    for p in pokemon:
        if x[p].X>0.5:
            for q in pokemon:
                if coverage[(p,q)] == 1:
                    print(f"{p} covers {q}")
                    covered.add(q)
    ##Checking to make sure the number of covered pokemon matches total pokemon 
    print(len(covered))
    print(len(pokemon))
else:
    print("Model couldn't hang")