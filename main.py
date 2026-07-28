import pygame
from config import WIDTH, HEIGHT
from states import MenuState, PlayState, GameOverState

class Game:
    def __init__(self):
        """
        Inicializa o jogo, a tela, o relógio e os estados.
        """
        pygame.init()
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

            # Configura o próximo estado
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
        while self.running:
            self.clock.tick(60)
            self.event_loop()
            self.change_state()
            self.update()
            self.draw()
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
