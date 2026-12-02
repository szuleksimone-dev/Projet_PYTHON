import pygame
from constants import TILE_SIZE


class RoadTile:

    def __init__(self, col: int, row: int, tile_type: str = "road"):
        self.col = col
        self.row = row
        self.tile_type = tile_type
        
       # Définition des propriétés physiques selon le type de terrain
        if self.tile_type == "ice":
            self.grip = 0.015              # Rattrapage très faible : glisse très longue et ample
            self.traction_factor = 0.50    # Accélération/freinage limités : les roues patinent
            self.drift_threshold = 3.0     # Part en drift quasi immédiatement dès qu'on tourne
            self.drift_friction = 0.995    # Garde presque toute sa vitesse pendant la glissade

        elif self.tile_type == "grass":
            self.grip = 0.05               # Rattrapage faible : la voiture dérive facilement sur l'herbe
            self.traction_factor = 0.50    # Motricité réduite : relance plus lente hors piste
            self.drift_threshold = 7.0     # Décroche vite si on braque en courbe
            self.drift_friction = 0.975    # Freine un peu plus que la route en glissant

        elif self.tile_type == "terre":
            self.grip = 0.035              # Glisse marquée et fluide style rallye
            self.traction_factor = 0.70    # Motricité correcte pour enchaîner les virages en glisse
            self.drift_threshold = 5.0     # Déclenche le drift très facilement au volant
            self.drift_friction = 0.988    # Maintient bien la vitesse en travers

        elif self.tile_type == "empty":
            self.grip = 0.0                # Aucun grip (tuile hors-piste / téléportation)
            self.traction_factor = 0.0     # Aucune traction
            self.drift_threshold = 0.0     # Aucun seuil de drift
            self.drift_friction = 0.0      # Aucun frottement appliqué

        else:  # "road"
            self.grip = 0.08               # Assez souple pour laisser glisser l'arrière sans coller sur des rails
            self.traction_factor = 0.90    # Bonne accélération et bon freinage sans emballement
            self.drift_threshold = 8.0     # Drift accessible dès un braquage marqué
            self.drift_friction = 0.982    # Conserve bien l'élan pendant un long drift

        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))

        # Couleur différente selon le type pour tester visuellement 
        if self.tile_type == "ice":
            surface.fill((200, 220, 255))  # Bleu glacier
        elif self.tile_type == "grass":
            surface.fill((50, 150, 50))    # Vert herbe
        elif self.tile_type == "terre":
            surface.fill((140, 85, 45))    # Marron terre
        elif self.tile_type == "fence":
            surface.fill((128, 0, 32))   # rouge bordure
        else:
            surface.fill((80, 80, 90))     # Gris route

        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)

        self.sprite = surface
        return self.sprite
