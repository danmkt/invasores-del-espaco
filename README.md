# Space Invaders (Pygame)

Um remake moderno do clássico Space Invaders, feito em Python usando a biblioteca Pygame.

## Como jogar

- **Movimentação:** Use as teclas A/D ou as setas para mover a nave para a esquerda/direita.
- **Atirar:** Pressione a barra de espaço para disparar lasers.
- **Power-ups:** Colete power-ups para ganhar escudo, super tiro ou recuperar vida.
- **Objetivo:** Derrote todas as ondas de inimigos e faça a maior pontuação possível!

## Requisitos

- Python 3.8+
- Pygame 2.x

## Instalação

1. Clone este repositório:
   ```bash
   git clone https://github.com/SEU_USUARIO/space_invaders.git
   cd space_invaders
   ```
2. Instale as dependências:
   ```bash
   pip install pygame
   ```
3. Execute o jogo:
   ```bash
   python main.py
   ```

## Estrutura do Projeto

- `main.py` — Código principal do jogo
- `states.py` — Estados do jogo (menu, partida, game over)
- `classes.py` — Entidades do jogo (nave, inimigos, lasers, power-ups)
- `utils.py` — Utilitários compartilhados (carregamento de assets, sons, colisão, desenho de texto)
- `assets/` — Imagens e sons do jogo
    - `pixel_ship_*.png` — Sprites das naves
    - `pixel_laser_*.png` — Sprites dos lasers
    - `background-black.png` — Fundo do jogo
    - `sounds/` — Efeitos sonoros e música

## Créditos
- Sprites: [Kenny.nl](https://kenney.nl/assets/space-shooter-extension)
- Sons: [OpenGameArt](https://opengameart.org/)


## Licença
Este projeto é open-source e pode ser usado livremente para fins educacionais e não comerciais.

---

Divirta-se jogando e sinta-se à vontade para contribuir!
