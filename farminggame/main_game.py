

import pygame, math, random, sys
from math import *

import particle_module, text_module, map_loader, recipes
from particle_module import dist_between_points
from map_loader import map_data
from recipes import PickupObject

class CauldronObject:
    def __init__(self, position):
        self.position = list(position)

        self.img = pygame.image.load("images/Cauldron.png").convert()
        self.img.set_colorkey((0, 0, 0))

        self.img_bg = pygame.image.load("images/Cauldron_Top.png").convert()
        self.img_bg.set_colorkey((0, 0, 0))

        self.rect = pygame.Rect(
            (self.position[0] - self.img.width * 0.2,
             self.position[1] + self.img.height / 2 - 16),
            (self.img.width * 0.4, 12)
        )
        self.trigger_rect = pygame.Rect(
            (self.position[0] - self.img.width * 0.5 + 3, self.position[1] - 20),
            (self.img.width - 6, 20)
        )

        self.potion_colour = (255, 255, 255)

        self.current_ingredients = []

    def update_colour(self):
        if len(self.current_ingredients) == 0:
            self.potion_colour = (0, 0, 0)
        elif len(self.current_ingredients) == 1:
            self.potion_colour = self.current_ingredients[0][1]
        elif len(self.current_ingredients) == 2:
            self.potion_colour = (self.current_ingredients[0][1][0],
                                  self.current_ingredients[1][1][1],
                                  self.current_ingredients[1][1][2])
        else:
            self.potion_colour = (self.current_ingredients[-1][1][0],
                                  self.current_ingredients[-2][1][1],
                                  self.current_ingredients[-3][1][2])

    def update(self, particle_list):
        self.update_colour()

    def add_ingredient(self, ingredient, particles, pickup_list):
        self.current_ingredients.append([ingredient.name, ingredient.colour])

        self.update_colour()

        splash_pos = [self.position[0] - camera_offset[0],
                      self.position[1] + (-cauldron.img.height / 2) + 14 - camera_offset[1]]
        particle_module.splash_effect(
            particles,
            splash_pos,
            colour=self.potion_colour,
            amount=10
        )
        particle_module.click_particles(
            particles,
            splash_pos,
            [self.potion_colour, self.potion_colour]
        )


        for output, recipe in recipes.recipe_list.items():
            ingredient_names = [value[0] for value in self.current_ingredients]
            if sorted(recipe) == sorted(ingredient_names):
                recipes.cook_TF_up(output,
                                   (splash_pos[0] + camera_offset[0],
                                    splash_pos[1] + camera_offset[1]),
                                   pickup_list)

                text_particle_list.append(
                    particle_module.text_particle(
                        [splash_pos[0], splash_pos[1] - 40],
                        f"{output.upper()} CREATED",
                        0.1,
                        -pi / 2,
                        (218, 218, 218),
                        10,
                        60,
                        0
                    )
                )

                self.current_ingredients.clear()
                return

        text_particle_list.append(
            particle_module.text_particle(
                [splash_pos[0], splash_pos[1] - 40],
                f"{ingredient.name.upper()} ADD",
                0.1,
                -pi / 2,
                (218, 218, 218),
                10,
                60,
                0
            )
        )

    def draw(self, global_timer, particles, camera_offset):
        image_position = (self.position[0] - cauldron.img.width / 2,
                          self.position[1] - cauldron.img.height / 2)

        image = pygame.Surface((self.img.width, self.img.height))
        image.set_colorkey((0, 0, 0))
        image.blit(self.img_bg, (0, 0))

        points_length = 36 - 12
        points = [
            (12, 21),
            (36, 21),
        ]
        for i in range(points_length // 3):
            point_pos = (36 - i * 3, 14 + sin((global_timer + i * 6) / 10) * 1.5)
            points.append(point_pos)

            if random.random() > 0.999 and self.potion_colour != (0, 0, 0):
                particle_module.splash_effect(
                    particles,
                    [image_position[0] + point_pos[0] - camera_offset[0],
                     image_position[1] + point_pos[1] - camera_offset[1]],
                    colour=self.potion_colour,
                    amount=1
                )

        if self.potion_colour != (0, 0, 0):
            pygame.draw.polygon(
                image,
                self.potion_colour,
                points
            )
        image.blit(self.img, (0, 0))

        return image, image_position

class PlayerObject:
    def __init__(self, position, size):
        self.frect = pygame.FRect(
            (position[0], position[1] + size[1] - 4),
            (size[0], 4)
        )

        self.image = pygame.Surface(size)
        self.image.set_colorkey((0, 0, 0))
        self.image.fill((218, 218, 218))

        self.rotation_mult = 0
        self.rotation_timer = 0

        self.velocity = [0, 0]
        self.speed = 1.5

        self.currently_held = None

    def x_collision(self, rect):
        if self.frect.centerx > rect.centerx:
            self.frect.left = rect.right
        elif self.frect.centerx < rect.centerx:
            self.frect.right = rect.left
    def y_collision(self, rect):
        if self.frect.centery > rect.centery:
            self.frect.top = rect.bottom
        elif self.frect.centery < rect.centery:
            self.frect.bottom = rect.top

    def movement(self, rects):
        self.frect.x += self.velocity[0]
        for rect in rects:
            if self.frect.colliderect(rect):
                self.x_collision(rect)

        self.frect.y += self.velocity[1]
        for rect in rects:
            if self.frect.colliderect(rect):
                self.y_collision(rect)

    def update(self, keys, rects):
        velocity_target = [0, 0]
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            velocity_target[1] = -self.speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            velocity_target[1] = self.speed
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            velocity_target[0] = -self.speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            velocity_target[0] = self.speed

        self.velocity[0] += (velocity_target[0] - self.velocity[0]) / 5
        self.velocity[1] += (velocity_target[1] - self.velocity[1]) / 5

        self.movement(rects)

        if abs(velocity_target[0]) + abs(velocity_target[1]) != 0:
            self.rotation_timer += 1
            self.rotation_mult += (1 - self.rotation_mult) / 5
        else:
            self.rotation_timer = 0
            self.rotation_mult += (-self.rotation_mult) / 5

        if self.currently_held != None:
            target_z = self.image.height + 5
            print(self.currently_held.z_pos)
            self.currently_held.z_pos += (target_z - self.currently_held.z_pos) / 5
            self.currently_held.frect.bottom += (self.frect.bottom - self.currently_held.frect.bottom) / 5
            self.currently_held.frect.centerx += (self.frect.centerx - self.currently_held.frect.centerx) / 5

    def draw(self):
        angle = sin(self.rotation_timer / 8) * self.rotation_mult * 10

        rot_image = pygame.transform.rotate(
            self.image,
            angle
        )

        return rot_image, (self.frect.centerx - rot_image.width / 2, self.frect.top - self.image.height + self.frect.height)

pygame.init()

screen_size = (600, 600)
zoom = 2
sim_size = (screen_size[0] // zoom, screen_size[1] // zoom)
screen = pygame.display.set_mode(screen_size, flags=pygame.RESIZABLE)

clock = pygame.Clock()

running = True

global particle_list
particle_list = []

global text_particle_list
text_particle_list = []

game_surf = pygame.Surface(sim_size)
game_surf.set_colorkey((0, 0, 0))

floor_surf = pygame.Surface(sim_size)
floor_surf.set_colorkey((0, 0, 0))

map_surf_data = map_loader.draw_map(map_data)

global_timer = 0
camera_offset = [0, 0]

player = PlayerObject((10, 10), (10, 20))
cauldron = CauldronObject([0, 0])

pickup_list = []
for i in range(10):
    pickup_list.append(PickupObject((random.randint(-50, 50),
                                    random.randint(-50, 50))))



while running:
    global_timer += 1

    game_surf.fill((0, 0, 0))
    floor_surf.fill((46, 34, 47))

    mouse_position = pygame.mouse.get_pos()
    mouse_position = [num // zoom for num in mouse_position]
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if player.currently_held != None:
                    player.currently_held.throw(
                        (player.frect.centerx - camera_offset[0],
                         player.frect.centery - camera_offset[1]),
                        (mouse_position[0],
                         mouse_position[1])
                    )
                    player.currently_held = None
                else:
                    for pickup in pickup_list:
                        if pickup.frect.colliderect(player.frect):
                            player.currently_held = pickup


    keys = pygame.key.get_pressed()


    # UPDATES ---------------------------------------------------------------------------------------------------------/

    camera_offset[0] += ((-sim_size[0] / 2) - camera_offset[0]) / 10
    camera_offset[1] += ((-sim_size[1] / 2) - camera_offset[1]) / 10

    player.update(keys, [cauldron.rect])
    cauldron.update(particle_list)

    for index, pickup in sorted(enumerate(pickup_list), reverse=True):
        if pickup.update(cauldron, particle_list, pickup_list):
            pickup_list.pop(index)

    for index, particle in sorted(enumerate(particle_list), reverse=True):
        if particle.update():
            particle_list.pop(index)

    for index, particle in sorted(enumerate(text_particle_list), reverse=True):
        if particle.update():
            text_particle_list.pop(index)

    # crop updates
    for tile in map_data["tiles"].values():
        if tile["current_crop"] is not None:
            tile["current_crop"].update()

    # DRAWING ---------------------------------------------------------------------------------------------------------/

    # floor images (dont need sorting)
    floor_surf.blit(particle_module.add_shadows(
        map_surf_data[0],
        (10, 10, 10),
        [1, 1]),
        (-map_surf_data[1][0] / 2 - camera_offset[0] - map_surf_data[2] / 2,
         -map_surf_data[1][1] / 2 - camera_offset[1] - map_surf_data[2] / 2))

    # Main images
    player_draw = player.draw()
    cauldron_draw = cauldron.draw(global_timer, particle_list, camera_offset)
    images = [
        (cauldron_draw[1], cauldron_draw[0], cauldron.rect.bottom),
        (player_draw[1], player_draw[0], player.frect.bottom),
    ]

    # all pickups
    for pickup in pickup_list:
        pickup_draw = pickup.draw(floor_surf, camera_offset)
        images.append((pickup_draw[1], pickup_draw[0], pickup.frect.bottom))

    # all crops
    for tile in map_data["tiles"].values():
        if tile["current_crop"] is not None:
            images += tile["current_crop"].draw(floor_surf, camera_offset, global_timer)

    sorted_images = sorted(images, key=lambda item: item[2])

    for values in sorted_images:
        world_pos = values[0]
        game_surf.blit(
            values[1],
            (world_pos[0] - camera_offset[0],
             world_pos[1] - camera_offset[1])
        )

    for particle in particle_list:
        particle.draw(game_surf)
    for particle in text_particle_list:
        particle.draw(game_surf, global_timer)

    # pygame.draw.rect(
    #     game_surf,
    #     (255, 0, 0),
    #     ((cauldron.rect.x - camera_offset[0], cauldron.rect.y - camera_offset[1]),
    #      cauldron.rect.size),
    #     1
    # )
    # pygame.draw.rect(
    #     game_surf,
    #     (0, 255, 0),
    #     ((cauldron.trigger_rect.x - camera_offset[0], cauldron.trigger_rect.y - camera_offset[1]),
    #      cauldron.trigger_rect.size),
    #     1
    # )
    # pygame.draw.rect(
    #     game_surf,
    #     (255, 0, 0),
    #     ((player.frect.x - camera_offset[0], player.frect.y - camera_offset[1]),
    #      player.frect.size),
    #     1
    # )

    screen.blit(pygame.transform.scale_by(floor_surf, 2), (0, 0))
    screen.blit(
        pygame.transform.scale_by(
            particle_module.add_shadows(
                game_surf,
                (10, 10, 10),
                [1, 1]),
            zoom),
        (0, 0)
    )
    pygame.display.flip()

    clock.tick(60)

pygame.quit()
sys.exit()