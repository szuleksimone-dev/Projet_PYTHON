
# Kart-Engine v2.3

"""
Configuration provisoire de la course.

Les positions seront adaptées aux circuits
définitifs créés par le membre 3.
"""

# Nombre de tours nécessaires pour gagner.
LAPS_TO_WIN = 3


# Positions checkpoints et ligne d'arrivée
RACE_CONFIGS = {
    0:{  #circuit 1
        "checkpoints":[
            [(x,14) for x in range (26,30)],
            [(10,y) for y in range (18,22)],
            [(x,8) for x in range (2,6)]
        ],
        "finish_positions": [(9,y) for y in range (0,7)],
        "boost_positions": [(24, 2), (6, 16), (18,20)]
    },
    1:{  #circuit 2
        "checkpoints":[
            [(x,16) for x in range (26,31)],
            [(14,y) for y in range (9,13)],
            [(x,15) for x in range (2,6)]
        ],
        "finish_positions": [(9,y) for y in range (0,8)],
        "boost_positions": [(3, 6), (16, 2), (16, 4), (10,21), (24,21)]
    }
}



def get_race_config(circuit_idx=0):
    """
    Retourne les paramètres de la course.

    Une copie des listes évite de modifier
    la configuration originale.
    """
    config = RACE_CONFIGS[circuit_idx]
    return {
        "checkpoints" : [
            positions.copy() for positions in config["checkpoints"]
        ],
        "finish_positions": config["finish_positions"].copy(),
        "laps_to_win": LAPS_TO_WIN,
        "boost_positions": config["boost_positions"].copy()
    }
