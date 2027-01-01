# -*- coding: utf-8 -*-
"""
Created on Tue Mar 14 10:14:57 2023

@author: User
"""

# RGB Colores
Black = (0, 0, 0)
White =(255, 255, 255)
Green = (0, 255, 0)
Red = (255, 0, 0)
Blue = (0, 0, 255)

# Blocks 

#Tamaño de los Bloques
sizeBlocks = 32;
#Cantidad de Bloques
numBlocksX = 35;
numBlocksY = 18; 

screen_size_x = sizeBlocks*numBlocksX
screen_size_y = sizeBlocks*numBlocksY

general_speed=4

import pygame, sys

pygame.init()

from audio import AudioManager

from scenes import titleScreen, gamescreen, mainMenu, creditsScreen, mapSelector, Scene

size = (screen_size_x, screen_size_y) # Tamaño de la ventana
screen = pygame.display.set_mode(size) #Crear ventana
clock = pygame.time.Clock()

#---------Escena-----
scene = 'T' # //'T' = TitleScreen / 'I' = Menu Inicio / 'G' = Juego / 'M' = Mapas / 'E' = Editor de Mapas / 'C' = Creditos / 'H' = ¿Cómo Jugar?
previous_scene = None
mouse_click_up = False
map_selector_mouse_down = False

#--------Title

titleSBackground = pygame.image.load("../shared_files/data/titleScreen/only_background.png").convert_alpha();
titleSPlayer1 = pygame.image.load("../shared_files/data/titleScreen/player_azul.png").convert_alpha();
titleSPlayer2 = pygame.image.load("../shared_files/data/titleScreen/player_rojo.png").convert_alpha();
titleSTitle = pygame.image.load("../shared_files/data/titleScreen/title.png").convert_alpha();
titleSBomb = pygame.image.load("../shared_files/data/titleScreen/bombAnimation.png").convert_alpha();
titleHow = pygame.image.load("../shared_files/data/titleScreen/pantalla controles.png").convert_alpha();
titleSfade=0 #

audio = AudioManager()
scene_title_screen=titleScreen(titleSBackground, audio, 'T',titleSBomb)
pixelFont = pygame.font.Font("../shared_files/data/fonts/monogram_extended.ttf",35)
pixelFont50 =pygame.font.Font("../shared_files/data/fonts/monogram_extended.ttf",50)
textpresspace = pixelFont.render("Presione espacio para continuar", 0, 'gray30')



#--------------Main Menu
pixelFont = pygame.font.Font("../shared_files/data/fonts/monogram_extended.ttf",60)

#----------------- Scenes
scene_menu = mainMenu(titleSBackground, audio, 'I', pixelFont, titleSBomb)
scene_howtoplay = Scene(titleHow, audio, 'H')
scene_game_screen = gamescreen(audio,'G',titleSBomb, pixelFont50)
scene_map_selector = mapSelector(
    titleSBackground,
    audio,
    'M',
    pygame.font.Font("../shared_files/data/fonts/monogram_extended.ttf", 20),
    scene_game_screen
)

#-------credits
credits_title_font = pygame.font.Font("../shared_files/data/fonts/monogram_extended.ttf", 40)
credits_section_font = pygame.font.Font("../shared_files/data/fonts/monogram_extended.ttf", 35)
credits_body_font = pygame.font.Font("../shared_files/data/fonts/monogram_extended.ttf", 30)
scene_credits = creditsScreen(
    titleSBackground,
    audio,
    'C',
    credits_title_font,
    credits_section_font,
    credits_body_font
)


def events():
    global mouse_click_up, map_selector_mouse_down
    mouse_click_up = False
    for event in pygame.event.get():
        #print(event)
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            map_selector_mouse_down = scene == 'M'
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            mouse_click_up = map_selector_mouse_down
            map_selector_mouse_down = False
# playes initials



        
while True:    
    events()
    audio.update(scene)
    screen.fill(White) #color de fondo y limpia pantalla
    keys = pygame.key.get_pressed()
    #------------ ZONA DE DIBUJO -----------------#  
    #//'T' = TitleScreen / 'I' = Menu Inicio / 'G' = Juego / 'M' = Mapas / 'E' = Editor de Mapas / 'C' = Creditos / 'H' = ¿Cómo Jugar?
    if scene == 'T':
        scene_title_screen.show(screen, titleSTitle, titleSPlayer1, titleSPlayer2, keys, textpresspace)
        scene = scene_title_screen.get_next_scene()
        
    elif scene == 'I':
        scene_menu.show(screen, titleSTitle)
        scene = scene_menu.get_next_scene()
        if scene == 'G':
            scene_game_screen.start_random_game()
    elif scene == 'G':
        scene_game_screen.show(screen, titleSBomb)
        scene = scene_game_screen.get_next_scene()
    
    elif scene == 'H':
        scene_howtoplay.show(screen)
        scene = scene_howtoplay.get_next_scene()

    elif scene == 'C':
        scene_credits.show(screen)
        scene = scene_credits.get_next_scene()

    elif scene == 'M':
        if previous_scene != 'M':
            scene_map_selector.reset_for_entry()
        scene_map_selector.show(screen, mouse_click_up)
        scene = scene_map_selector.get_next_scene()
        
    
    elif scene == 'E':
        pygame.quit()
        sys.exit()
        
        
    
        
    
    #-----------FIN ZONA DE DIBUJO ---------------#

    #Actualizar pantalla
    pygame.display.flip()
    clock.tick(60)
    previous_scene = scene
