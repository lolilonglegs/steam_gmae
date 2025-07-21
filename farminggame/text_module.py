


import pygame, math, sys, random, time

pygame.init()
pygame.font.init()

global alphabet

alphabet = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W",
    "X", "Y", "Z", "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t",
    "u", "v", "w", "x", "y", "z", ".", "-", ",", ":", "'", "!", "?", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
    " ", "(", ")", "+", "/", "%",
]

def add_shadows(surf, colour=(250, 250, 250), offset=[0, 1]):
    shadow_surf = pygame.Surface((surf.width + 2, surf.height + 2))
    shadow_surf.set_colorkey((0, 0, 0))

    mask = pygame.mask.from_surface(surf)
    mask_surf = mask.to_surface()
    mask_surf.set_colorkey((0, 0, 0))
    mask_surf.fill(colour, special_flags=pygame.BLEND_RGB_MULT)

    shadow_surf.blit(mask_surf, (1 + offset[0], 1 + offset[1]))
    shadow_surf.blit(surf, (1, 1))

    return shadow_surf

def create_gradient(colour_list, size, width, global_timer):
    grad_surf = pygame.Surface((size[0], size[1]))
    len_cols = len(colour_list)

    for i in range(math.ceil(size[0] / width) + (len_cols * 2)):
        pos = i - len_cols
        offset = (global_timer / 2) % (width * len_cols)
        pygame.draw.line(grad_surf, colour_list[pos % len_cols],
                         (pos * width + offset, -width),
                         (pos * width + offset - (size[1]), size[1] + width),
                         width)

    return grad_surf


class font_class:
    def __init__(self, font_str, size):
        self.letters = {} # A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z, a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r, s, t, u, v, w, x, y, z, ., -, ,, :, ', !, ?, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
        self.base_font = pygame.Font(font_str, size)

        global alphabet
        for char in alphabet:
            char_img = self.base_font.render(char, False, (255, 255, 255), (0, 0, 0))
            char_img.set_colorkey((0, 0, 0))
            self.letters[char] = char_img

    def get_dimensions(self, text,
                       shadow=False,
                       sin=False,
                       wrapping=-1):
        width = 0
        current_width = 0
        height = 0
        height_mult = 1
        offsets = [0, 0]
        for index, letter in enumerate(text):
            base_letter_img = self.letters[letter]
            current_width += self.letters[letter].width
            if current_width > width:
                width = current_width
            if wrapping != -1 and current_width > wrapping:
                current_width = 0
                height_mult += 1
            if self.letters[letter].height > height:
                height = self.letters[letter].height
        if shadow != False:
            offsets[1] += 1
            offsets[0] += 1
        if sin != False: offsets[1] += sin * 2

        return width + offsets[0], (height * height_mult) + offsets[1]

    def draw(self, surf, text, pos, global_timer,
             shadow=False, sin=False, colour=(255, 255, 255),
             scroll=[], shake=0, centered=False, wrapping=-1): # shadow = colour, sin = magnitude
        current_width = 0
        width = 0
        height = 0
        height_mult = 1
        offsets = [0, 0]
        for index, letter in enumerate(text):
            base_letter_img = self.letters[letter]
            current_width += self.letters[letter].width
            if current_width > width:
                width = current_width
            if wrapping != -1 and current_width > wrapping:
                current_width = 0
                height_mult += 1
            if self.letters[letter].height > height:
                height = self.letters[letter].height
        if shadow != False:
            offsets[1] += 1
            offsets[0] += 1
        if sin != False: offsets[1] += sin * 2

        surf_width, surf_height = self.get_dimensions(text, shadow, sin, wrapping)
        text_surf = pygame.Surface((surf_width, surf_height))
        text_surf.set_colorkey((0, 0, 0))

        x_offset = 0
        y_offset = 0
        for index, letter in enumerate(text):
            base_letter_img = self.letters[letter]
            temp_offset = [offsets[0] // 2, offsets[1] // 2]

            if shadow != False:
                base_letter_img = add_shadows(base_letter_img, shadow, [1, 1])
                temp_offset[0] -= 1
                temp_offset[1] -= 1

            if sin != False:
                temp_offset[1] += math.sin((global_timer + index * 5) / 10) * sin

            shake_offset = [
                random.randint(-shake, shake),
                random.randint(-shake, shake),
            ]
            for index in range(len(shake_offset)):
                for i in range(4):
                    if shake_offset[index] != 0:
                        shake_offset[index] = random.randint(-shake, shake)
                    else:
                        break
            temp_offset[0] += shake_offset[0]
            temp_offset[1] += shake_offset[1]

            text_surf.blit(base_letter_img, (x_offset + temp_offset[0],
                                             y_offset + temp_offset[1]))

            x_offset += self.letters[letter].width
            if x_offset > wrapping and wrapping != -1:
                x_offset = 0
                y_offset += height

        text_surf.fill(colour, special_flags=pygame.BLEND_RGB_MULT)
        if len(scroll) != 0:
            text_surf.blit(create_gradient(scroll, text_surf.size, 10, global_timer), (0, 0), special_flags=pygame.BLEND_RGB_MULT)

        if centered:
            surf.blit(text_surf, (pos[0] - x_offset / 2, pos[1] + y_offset))
        else:
            surf.blit(text_surf, (pos[0], pos[1]))
        return x_offset

daydream = font_class("fonts/Daydream.ttf", 10)
bitrimus = font_class("fonts/Bitrimus.ttf", 16)
doomed = font_class("fonts/doomed.ttf", 12)
game_font = font_class("fonts/Game-Font.ttf", 16)
nokia = font_class("fonts/nokiafc22.ttf", 8)
pirata = font_class("fonts/PirataOne-Regular.ttf", 14)
pixelated = font_class("fonts/pixelated.ttf", 8)
B = font_class("fonts/04B_03__.ttf", 8)
mma = font_class("fonts/Dream MMA.ttf", 20)


nokia_big = font_class("fonts/nokiafc22.ttf", 16)

if __name__ == "__main__":

    screen_size = (600, 600)
    zoom = 2
    sim_size = [int(num / zoom) for num in screen_size]
    screen = pygame.display.set_mode(screen_size)
    pygame.display.set_caption("font testing")


    running = True
    clock = pygame.time.Clock()

    game_surf = pygame.Surface(sim_size)

    global_timer = 0

    while running:
        game_surf.fill((0, 0, 0))
        global_timer += 1

        # mos_pos
        mos_pos = [num / zoom for num in pygame.mouse.get_pos()]
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # rendering font
        daydream.draw(game_surf, "Hello World (daydream)", (20, 20), global_timer, sin=3, scroll=[
            (156, 79, 150),
            (255, 99, 85),
            (251, 169, 73),
            (250, 228, 66),
            (139, 212, 72),
            (42, 168, 242)
        ],
                      shadow=(0, 0, 0))
        mma.draw(game_surf, "timereversal", (20, 200), global_timer,
                 colour=(107, 62, 117),
                shadow=(10, 10, 10))

        x_offset = 0
        x_offset += doomed.draw(game_surf, "Hello World (", (20, 40), global_timer, shadow=(10, 10, 10), colour=(139, 0, 0))
        x_offset += doomed.draw(game_surf, "doomed", (20 + x_offset, 40), global_timer, shadow=(10, 10, 10), colour=(139, 0, 0), shake=1)
        doomed.draw(game_surf, ")", (20 + x_offset, 40), global_timer, shadow=(10, 10, 10), colour=(139, 0, 0))


        B.draw(game_surf, "Hello World (04b)", (20, 60), global_timer, shadow=(10, 10, 10))

        #imbbed effects
        x_offset = 0
        x_offset += pirata.draw(game_surf, "Hello World (", (20 + x_offset, 80), global_timer)
        x_offset += pirata.draw(game_surf, "pirata", (20 + x_offset, 80), global_timer, sin=3)
        pirata.draw(game_surf, ")", (20 + x_offset, 80), global_timer)

        x_offset = 0
        x_offset += game_font.draw(game_surf, "Hello World (", (20 + x_offset, 100), global_timer, sin=3)
        x_offset += game_font.draw(game_surf, "game font", (20 + x_offset, 100), global_timer, shadow=(10, 10, 10), colour=(120, 250, 100))
        game_font.draw(game_surf, ")", (20 + x_offset, 100), global_timer, sin=3)

        # all
        x_offset = 0
        nokia.draw(game_surf, "Hello World (nokia)", (20, 120), global_timer, shadow=(10, 10, 10), colour=(120, 100, 250), sin=2)

        # scrolling colours
        bitrimus.draw(game_surf, "Hello World (bitrimus)", (20, 140), global_timer, scroll=[(255, 0, 0),
                                                                            (0, 255, 0),
                                                                            (0, 0, 255)])
        pixelated.draw(game_surf, "Hello World (pixelated)", (20, 160), global_timer, scroll=[
            (255, 130, 116),
            (213, 60, 106),
            (124, 24, 60),
            (70, 14, 43),
            (124, 24, 60),
            (213, 60, 106),
        ],
                       shadow=(10, 10, 10))


        screen.blit(pygame.transform.scale_by(game_surf, zoom), (0, 0))
        pygame.display.flip()

        clock.tick(60)

    pygame.quit()
    sys.exit()