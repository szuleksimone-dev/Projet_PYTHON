
# Kart-Engine v2.3

import pygame

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT,
    COLOR_PANEL, COLOR_PANEL_BORDER, GameState
)

from model.game_model import GameModel


class GameView:
    """
    Partie MVC : Vue.

    Affiche le menu, les circuits, les checkpoints,
    la ligne d'arrivée et les deux voitures.

    La vue ne modifie pas les données du modèle.
    """

    def __init__(self, screen: pygame.Surface):
        """
        Initialise l'écran et les polices du jeu.
        """
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont(
            "Arial", 18, bold=True
        )

    def draw(self, model: GameModel) -> None:
        """
        Appel : Depuis GameController.render().

        Affiche l'écran selon l'état du jeu.
        """
        self.screen.fill(COLOR_BG)

        if model.state == GameState.MENU:
            self._draw_menu(model)

        elif model.state == GameState.CIRCUIT_SELECTION:
            self._draw_circuit_selection(model)

        elif model.state == GameState.RACING:
            self._draw_racing(model)

        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """
        Affiche les options du menu principal.
        """
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT
        )
        self.screen.blit(
            title_surf,
            title_surf.get_rect(center=(cx, 160))
        )

        options = [
            ("JOUER (Enter)", GameState.RACING),
            ("QUITTER (Escape)", None)
        ]

        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)

            pygame.draw.rect(
                self.screen, COLOR_PANEL,
                rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, COLOR_PANEL_BORDER,
                rect, 2, border_radius=8
            )

            text_surf = self.font.render(
                label,
                True,
                COLOR_ACCENT if i == 0 else COLOR_TEXT
            )
            self.screen.blit(
                text_surf,
                text_surf.get_rect(center=rect.center)
            )

    def _draw_circuit_selection(self, model: GameModel) -> None:
        """
        Affiche les circuits et met en évidence
        le circuit sélectionné.
        """
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Sélectionnez un circuit",
            True,
            COLOR_ACCENT
        )
        self.screen.blit(
            title_surf,
            title_surf.get_rect(center=(cx, 160))
        )

        for i, circuit_name in enumerate(model.circuit_list):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)

            if i == model.selected_circuit_idx:
                bg_color = COLOR_ACCENT
                text_color = COLOR_BG
            else:
                bg_color = COLOR_PANEL
                text_color = COLOR_TEXT

            pygame.draw.rect(
                self.screen, bg_color,
                rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, COLOR_PANEL_BORDER,
                rect, 2, border_radius=8
            )

            text_surf = self.font.render(
                circuit_name, True, text_color
            )
            self.screen.blit(
                text_surf,
                text_surf.get_rect(center=rect.center)
            )

        instructions = self.font.render(
            "Flèches: Naviguer  |  Entrée: Valider  |  Échap: Retour",
            True,
            COLOR_TEXT
        )
        self.screen.blit(
            instructions,
            instructions.get_rect(
                center=(cx, WINDOW_HEIGHT - 50)
            )
        )

    def _draw_racing(self, model: GameModel) -> None:
        """
        Appel : Depuis draw(), pendant la course.

        Affiche le terrain, les checkpoints,
        la ligne d'arrivée et les deux voitures.
        """
        if model.circuit is None:
            return

        # Dessine les cases du circuit.
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(
                    sprite,
                    (col_idx * TILE_SIZE, row_idx * TILE_SIZE)
                )

        # Dessine les points de passage et l'arrivée.
        self._draw_race_markers(model)

        # Dessine les zones de boost
        self._draw_boosts(model)

        # Dessine les deux voitures au-dessus du circuit.
        for car in (model.car, model.car2):
            if car is not None:
                surf, rect = car.get_rotated_sprite()
                self.screen.blit(surf, rect)

        # Affichage du compteur de tours des 2 joueurs
        self._draw_lap_counter(model)
        self._draw_timer(model)

        # Affiche le décompte par-dessus le circuit
        self._draw_countdown(model)

        # Affiche le résultat lorsque la course est terminée.
        if model.is_race_finished():
            self._draw_victory(model)

    def _draw_race_markers(self, model: GameModel) -> None:
        """
        Appel : Depuis _draw_racing().

        Dessine les checkpoints en jaune et
        la ligne d'arrivée en damier.

        Les positions viennent de RaceCoordinator.
        Cette méthode ne modifie pas les règles de course.
        """
        race = model.race_coordinator

        if race is None:
            return

        # Affichage des checkpoints.
        for checkpoint in race.checkpoints:    
            for col, row in checkpoint:
                x = col * TILE_SIZE
                y = row * TILE_SIZE

                rect = pygame.Rect(
                    x + 4, y + 4,
                    TILE_SIZE - 8, TILE_SIZE - 8
                )

                # Contour jaune autour de chaque checkpoint.
                pygame.draw.rect(
                    self.screen,
                    (255, 220, 0),
                    rect,
                    4,
                    border_radius=8
                )

                # Texte CP au centre de la case.
                label = self.small_font.render(
                    "CP", True, (255, 220, 0)
                )
                self.screen.blit(
                    label,
                    label.get_rect(
                        center=(
                            x + TILE_SIZE // 2,
                            y + TILE_SIZE // 2
                        )
                    )
                )

        # Affichage de la ligne d'arrivée.
        for i, (col, row) in enumerate(sorted(race.finish_positions)):
            x = col * TILE_SIZE
            y = row * TILE_SIZE

            # Pour alterner noir et blanc 
            color = (255, 255, 255) if i%2 ==0 else (0,0,0)
            pygame.draw.rect(
                self.screen, 
                color,
                pygame.Rect(x,y,TILE_SIZE, TILE_SIZE)
            )

    def _draw_boosts(self, model: GameModel) -> None:
        """Affiche les zones de boost présentes sur le circuit."""
        if model.special_blocks is None:
            return

        for col, row in model.special_blocks.boost_positions:
            x = col * TILE_SIZE
            y = row * TILE_SIZE

            # Fond jaune pour identifier le boost.
            pygame.draw.rect(
                self.screen,
                (0, 255, 255),
                (x + 3, y + 3, TILE_SIZE - 6, TILE_SIZE - 6),
                border_radius=5
            )

            # Lettre B au centre de la case.
            text = self.small_font.render("B", True, (30, 30, 30))
            self.screen.blit(
                text,
                text.get_rect(
                    center=(x + TILE_SIZE // 2, y + TILE_SIZE // 2)
                )
            )

    def _draw_lap_counter(self, model: GameModel) -> None:
        """
        Affiche le nombre de tours effectués par chaque joueur.*
        Données viennent de RzceCoordinator.
        """

        race = model.race_coordinator

        if race is None:
            return 

        # Informations sur les tours.
        player1_laps = race.laps["player1"]
        player2_laps = race.laps["player2"]
        total_laps = race.laps_to_win

        # Panneau en haut à droite.
        panel = pygame.Rect(WINDOW_WIDTH - 210, 55, 195, 85)

        pygame.draw.rect(
            self.screen, COLOR_PANEL, panel, border_radius=8
        )

        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER, panel, 2,
            border_radius=8
        )

        # Texte du compteur pour chaque joueur.
        player1_text = self.small_font.render(
            f"Joueur 1 : {player1_laps}/{total_laps}",
            True,
            COLOR_TEXT
        )

        player2_text = self.small_font.render(
            f"Joueur 2 : {player2_laps}/{total_laps}",
            True,
            COLOR_TEXT
        )

        self.screen.blit(
            player1_text,
            (panel.x + 12, panel.y + 15)
        )

        self.screen.blit(
            player2_text,
            (panel.x + 12, panel.y + 45)
        )

    def _draw_timer(self, model: GameModel) -> None:
        """
        Affiche le temps écoulé depuis le début de la course.
        """
        # Conversion du temps en minutes et secondes.
        total_seconds = int(model.elapsed_time)
        minutes = total_seconds // 60
        seconds = total_seconds % 60

        timer_font = pygame.font.SysFont("Arial", 26, bold=True)

        timer_text = timer_font.render(
            f"Chrono : {minutes:02d}:{seconds:02d}",
            True,
            COLOR_TEXT
        )

        timer_rect = timer_text.get_rect(
            topright=(WINDOW_WIDTH - 25, 20)
        )

        # Rectangle de fond plus foncé
        background_rect = pygame.Rect(
            timer_rect.x - 10,
            timer_rect.y - 6,
            timer_rect.width + 20,
            timer_rect.height + 12
        )

        pygame.draw.rect(
            self.screen,
            (40, 40, 50),   # couleur foncée
            background_rect,
            border_radius=8
        )

        pygame.draw.rect(
            self.screen,
            COLOR_PANEL_BORDER,
            background_rect,
            2,
            border_radius=8
        )

        self.screen.blit(timer_text, timer_rect)

    
    def _draw_countdown(self, model: GameModel) -> None:
        """Affiche le décompte au centre du circuit."""
        if not model.countdown_text:
            return

        # Petit panneau au centre de l'écran
        rect = pygame.Rect(
            WINDOW_WIDTH // 2 - 100,
            WINDOW_HEIGHT // 2 - 60,
            200, 120
        )

        pygame.draw.rect(
            self.screen, COLOR_PANEL, rect, border_radius=12
        )

        # Texte du décompte
        font = pygame.font.SysFont("Arial", 55, bold=True)
        text = font.render(
            model.countdown_text, True, COLOR_ACCENT
        )

        self.screen.blit(
            text, text.get_rect(center=rect.center)
        )


    def _draw_victory(self, model: GameModel) -> None:
        """Affiche le gagnant et son temps à la fin de la course."""
        race = model.race_coordinator

        if race is None or race.winner is None:
            return

        # Couleur et nom du joueur gagnant
        if race.winner == "player1":
            winner_name = "orange"
            winner_color = (255, 165, 0)
        else:
            winner_name = "violet"
            winner_color = (145, 70, 200)

        # Panneau au centre de l'écran
        panel = pygame.Rect(
            WINDOW_WIDTH // 2 - 240,
            WINDOW_HEIGHT // 2 - 130,
            480, 260
        )

        pygame.draw.rect(
            self.screen, COLOR_PANEL, panel, border_radius=12
        )
        pygame.draw.rect(
            self.screen, COLOR_PANEL_BORDER, panel, 3,
            border_radius=12
        )

        # Message de victoire
        title_font = pygame.font.SysFont("Arial", 32, bold=True)

        title = title_font.render(
            f"Le joueur {winner_name} a gagne !",
            True,
            winner_color
        )
        self.screen.blit(
            title, title.get_rect(center=(panel.centerx, panel.y + 65))
        )

        # Temps final
        total_seconds = int(model.elapsed_time)
        minutes = total_seconds // 60
        seconds = total_seconds % 60

        time_text = self.font.render(
            f"Temps : {minutes:02d}:{seconds:02d}",
            True,
            COLOR_TEXT
        )
        self.screen.blit(
            time_text,
            time_text.get_rect(center=(panel.centerx, panel.y + 130))
        )

        # Indication pour quitter
        info = self.small_font.render(
            "Echap : Retour au menu",
            True,
            COLOR_TEXT
        )
        self.screen.blit(
            info,
            info.get_rect(center=(panel.centerx, panel.y + 205))
        )


        


