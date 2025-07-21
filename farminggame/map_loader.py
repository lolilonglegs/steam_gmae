


import pygame, math, random, sys
from math import *

import recipes

global tile_size
tile_size = 24

def draw_map(data):
    global tile_size

    world_bounds = [[0, 0],
                    [0, 0]]
    for pos_string, value in data["tiles"].items():
        world_pos = [int(num) * tile_size for num in pos_string.split(";")]

        # max and min x
        if world_pos[0] < world_bounds[0][0]:
            world_bounds[0][0] = world_pos[0]
        elif world_pos[0] > world_bounds[1][0]:
            world_bounds[1][0] = world_pos[0]
        # max and min y
        if world_pos[1] < world_bounds[0][1]:
            world_bounds[0][1] = world_pos[1]
        elif world_pos[1] > world_bounds[1][1]:
            world_bounds[1][1] = world_pos[1]

    world_size = (world_bounds[1][0] - world_bounds[0][0],
                  world_bounds[1][1] - world_bounds[0][1])

    world_surf = pygame.Surface((world_size[0] + tile_size * 2,
                                 world_size[1] + tile_size * 2))
    world_surf.set_colorkey((0, 0, 0))
    for pos_string, value in data["tiles"].items():
        world_pos = [int(num) * tile_size for num in pos_string.split(";")]

        pygame.draw.rect(
            world_surf,
            (110, 39, 39),
            ((world_pos[0] - world_bounds[0][0],
              world_pos[1] - world_bounds[0][1]),
             (tile_size, tile_size))
        )

    return world_surf, world_size, tile_size


map_data = {"tiles": {}}
# map_data = {
#     "tiles": {
#         "-1;-1": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [-1 * tile_size, -1 * tile_size], tile_size
#         )},
#         "0;-1": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [0 * tile_size, -1 * tile_size], tile_size
#         )},
#         "1;-1": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [1 * tile_size, -1 * tile_size], tile_size
#         )},
#         "-1;0": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [-1 * tile_size, 0 * tile_size], tile_size
#         )},
#         "0;0": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [0 * tile_size, 0 * tile_size], tile_size
#         )},
#         "1;0": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [1 * tile_size, 0 * tile_size], tile_size
#         )},
#         "-1;1": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [-1 * tile_size, 1 * tile_size], tile_size
#         )},
#         "0;1": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [0 * tile_size, 1 * tile_size], tile_size
#         )},
#         "1;1": {"tile_type": "dirt", "current_crop": recipes.PlantObject(
#             [1 * tile_size, 1 * tile_size], tile_size
#         )},
#     }
# }