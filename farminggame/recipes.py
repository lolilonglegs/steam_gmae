

import pygame, math, random, sys
from math import *

import particle_module
from particle_module import dist_between_points

class PickupObject:
    def __init__(self, position):
        self.frect = pygame.FRect(
            (position[0], position[1]),
            (10, 10)
        )
        self.z_pos = 0

        colours = [(245, 125, 74),
                   (30, 188, 115),
                   (77, 155, 230),
                   (246, 129, 129),
                   (168, 132, 243)]
        self.colour = random.choice(colours)

        self.image = pygame.Surface((10, 10))
        self.image.set_colorkey((0, 0, 0))
        self.image.fill(self.colour)

        self.is_held = False

        self.throw_timer = -1
        self.throw_timer_max = -1
        self.throw_distance = 0
        self.throw_target = [0, 0]
        self.starting_pos = [0, 0]
        self.throwing_z_start = 0
        self.throw_can_add = True

        self.velocity = 0
        self.direction = 0

        self.name = "ingredient test"

    def update(self, cauldron, particle_list, pickup_list):
        if self.throw_timer > 0:
            percent = self.throw_timer / self.throw_timer_max
            x = 1 - percent
            dist = abs(self.throw_distance)

            pos_to_go = [0, 0]

            height_mult = -(2 * x - 1) ** 2 + 1

            pos_to_go[0] = (self.starting_pos[0] * (1 - x)) + self.throw_target[0] * x
            pos_to_go[1] = (self.starting_pos[1] * (1 - x)) + self.throw_target[1] * x

            self.z_pos = ((dist / 3) * height_mult) + (self.throwing_z_start * (1 - x))

            if self.throw_timer == 1:
                self.velocity = (1 / self.throw_timer_max) * self.throw_distance
                self.z_pos = 0

                if self.frect.colliderect(cauldron.trigger_rect) and self.throw_can_add:
                    cauldron.add_ingredient(self, particle_list, pickup_list)
                    return True

            self.frect.topleft = pos_to_go
            self.throw_timer -= 1

        self.frect.x += cos(self.direction) * self.velocity
        self.frect.y += sin(self.direction) * self.velocity

        self.velocity += (-self.velocity) / 7

        return False

    def throw(self, start_pos, end_pos, can_add=True):
        self.throw_can_add = can_add

        self.throw_distance = dist_between_points(start_pos, end_pos)
        self.throw_timer = int(self.throw_distance / 4)
        self.throw_timer_max = self.throw_timer
        self.throw_target = [self.frect.x + (end_pos[0] - start_pos[0]),
                             self.frect.y + (end_pos[1] - start_pos[1])]
        self.starting_pos = [self.frect.x, self.frect.y]
        self.throwing_z_start = float(self.z_pos)

        self.direction = atan2((end_pos[1] - start_pos[1]), (end_pos[0]  - start_pos[0]))

    def draw(self, bg_surf, camera_offset):

        shadow_size = (14, 5)

        pygame.draw.ellipse(
            bg_surf,
            (10, 10, 10),
            (((self.frect.x + (self.frect.width - shadow_size[0]) / 2) - camera_offset[0],
              (self.frect.bottom - shadow_size[1] / 2 + 1) - camera_offset[1]),
             shadow_size)
        )

        return self.image, (self.frect.x, self.frect.y - self.z_pos)

class PlantObject:
    def __init__(self, position, tile_size):
        self.frect = pygame.Rect(
            (position[0] + 3 - tile_size / 2,
             position[1] + 3 - tile_size / 2),
            (tile_size - 6, tile_size - 6)
        )

        self.growth_colours = (
            (22, 90, 76),
            (35, 144, 99),
            (30, 188, 115),
            (145, 219, 105),
            (205, 223, 108)
        )

        self.growth_stage = 0
        self.growth_timer_max = 60
        self.growth_timer = self.growth_timer_max
        self.max_growth = 4

        self.max_height = 12

        blade_space = 4

        self.blades = []
        for x in range(self.frect.width // blade_space):
            for y in range(self.frect.height // blade_space):
                blade_surf = pygame.Surface((5, self.max_height * 2))
                blade_surf.set_colorkey((0, 0, 0))
                self.blades.append([blade_surf,
                                    (x * blade_space + random.randint(-1, 1) + 2,
                                     y * blade_space + random.randint(-1, 1) + 2)])

    def update(self):
        if self.growth_stage < self.max_growth:
            self.growth_timer -= 1
            if self.growth_timer < 0:
                self.growth_timer = self.growth_timer_max
                self.growth_stage += 1

    def draw(self, bg_surf, camera_offset, global_timer):
        blade_list = [] # image, position, bottom

        for blade in self.blades:
            blade_img = pygame.Surface((blade[0].width, blade[0].height))
            blade_img.set_colorkey((0, 0, 0))

            blade_height = self.max_height * (self.growth_stage / self.max_growth)
            blade_index = self.growth_stage
            if blade_index != 0:
                blade_index -= ((blade[1][0] + blade[1][1] - 1) * 17) % 2
            elif blade_index != 1:
                blade_index -= ((blade[1][0] + blade[1][1] - 1) * 17) % 3
            blade_colour = self.growth_colours[blade_index]

            blade_angle = 10 + sin((global_timer + blade[1][0] + blade[1][1] + self.frect.x + self.frect.y) / 20) * 20
            rot_img = pygame.transform.rotate(
                blade_img,
                blade_angle
            )
            pygame.draw.polygon(
                rot_img,
                blade_colour,
                (
                    (rot_img.width / 2 - 2, rot_img.height / 2),
                    (rot_img.width / 2 + 2, rot_img.height / 2),
                    (rot_img.width / 2 + blade_height * cos(radians(blade_angle) - pi / 2),
                     rot_img.height / 2 + blade_height * sin(radians(blade_angle) - pi / 2))
                )
            )

            blade_list.append((
                (self.frect.x + blade[1][0] - rot_img.width / 2,
                 self.frect.y + blade[1][1] - rot_img.height / 2),
                rot_img,
                self.frect.y + blade[1][1])
            )

        return blade_list

def cook_TF_up(output_name, position, pickup_list):
    if output_name == "ingredient test":
        new_pickup = PickupObject(list(position))

        pickup_list.append(new_pickup)

        angle = radians(random.randint(0, 360))
        end_pos = (
            new_pickup.frect.x + cos(angle) * 30,
            new_pickup.frect.y + sin(angle) * 30
        )
        new_pickup.throw(new_pickup.frect.topleft, end_pos, can_add=False)

recipe_list = {
    "ingredient test": [
        "ingredient test",
        "ingredient test",
        "ingredient test"
    ]
}