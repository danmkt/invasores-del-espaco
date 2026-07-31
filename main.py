import logging
import sys

import pygame

from classes import AssetLoadError
from config import WIDTH, HEIGHT
from states import MenuState, PlayState, GameOverState

logger = logging.getLogger(__name__)

class Game:
    def __init__(self):
        """
        Inicializa o jogo, a tela, o relógio e os estados.
        """
        self._init_pygame()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Space Invaders")
        self.clock = pygame.time.Clock()
        self.running = True
        self.persistent_data = {}

        self.states = {
            "MENU": MenuState(),
            "PLAY": PlayState(),
            "GAME_OVER": GameOverState()
        }
        self.current_state_name = "MENU"
        self.current_state = self.states[self.current_state_name]

    @staticmethod
    def _init_pygame():
        """
        Inicializa o pygame. O áudio é opcional: se o mixer falhar o jogo segue mudo.
        """
        successes, failures = pygame.init()
        if failures:
            logger.warning("%d módulo(s) do pygame falharam ao inicializar.", failures)
        if not pygame.display.get_init():
            raise RuntimeError("O módulo de vídeo do pygame não pôde ser inicializado.")
        if not pygame.font.get_init():
            raise RuntimeError("O módulo de fontes do pygame não pôde ser inicializado.")
        if pygame.mixer.get_init() is None:
            try:
                pygame.mixer.init()
            except pygame.error as exc:
                logger.warning("Áudio indisponível, o jogo rodará sem som: %s", exc)

    def event_loop(self):
        """
        Processa todos os eventos do Pygame e os passa para o estado atual.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            self.current_state.handle_event(event)

    def change_state(self):
        """
        Verifica se o estado atual terminou e transita para o próximo.
        """
        if self.current_state.done:
            # Guarda dados persistentes para o próximo estado
            self.persistent_data = self.current_state.persist
            next_state_name = self.current_state.next_state

            if next_state_name is None:
                self.running = False
                return

            if next_state_name not in self.states:
                raise RuntimeError(
                    f"Estado '{next_state_name}' solicitado por '{self.current_state_name}' "
                    f"não existe. Estados válidos: {sorted(self.states)}."
                )

            # Configura o próximo estado
            self.current_state.done = False
            self.current_state_name = next_state_name
            self.current_state = self.states[self.current_state_name]
            self.current_state.startup(self.persistent_data)

    def update(self):
        """Atualiza o estado atual."""
        self.current_state.update()

    def draw(self):
        """Desenha o estado atual na tela."""
        self.current_state.draw(self.screen)
        pygame.display.update()

    def run(self):
        """
        O loop principal do jogo.
        """
        try:
            while self.running:
                self.clock.tick(60)
                self.event_loop()
                self.change_state()
                self.update()
                self.draw()
        finally:
            pygame.quit()

def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    try:
        game = Game()
    except AssetLoadError as exc:
        logger.error("Falha ao carregar os assets do jogo: %s", exc)
        pygame.quit()
        return 1
    except RuntimeError as exc:
        logger.error("Falha ao inicializar o jogo: %s", exc)
        pygame.quit()
        return 1
    game.run()
    return 0

if __name__ == "__main__":
    sys.exit(main())
