# -*- coding: utf-8 -*-
"""
Created on Sat Mar 18 21:24:32 2023

@author: User
"""

#Tamaño de los Bloques
sizeBlocks = 32;
#Cantidad de Bloques
numBlocksX = 35;
numBlocksY = 18; 

screen_size_x = sizeBlocks*numBlocksX
screen_size_y = sizeBlocks*numBlocksY
import pygame
import SpriteSheet
from buttons import textbutton
import random
from tiles import bordered_block
from player import Player

def findPosition(txtmap, number):
    """
    Busca dentro del mapa de texto donde esta la ubicacion de algun jugador

    Parameters
    ----------
    txtmap : lista de strings
        Es el mapa leido como strings.
    number : int
        Es el numero de jugador.

    Returns
    -------
    int
        posicion en x.
    int
        posicion en Y.

    """
    
    for indiceY, level in enumerate(txtmap):
        for indiceX, char in enumerate(level):
            if char==number:
                return (indiceX*sizeBlocks,indiceY*sizeBlocks)
            
        
    return (0, 0)

class Scene():
    
    def __init__(self, fondo, audio, letra):
        self.letra = letra
        self.next_scene=letra
        self.fondo = fondo
        self.audio = audio
    
    def show(self, screen):
        self.next_scene = self.letra
        #dibujar el fondo
        screen.blit(self.fondo,(0,0))
    def get_next_scene(self):
        
        if pygame.key.get_pressed()[pygame.K_ESCAPE]:
            self.next_scene = 'I'
        
        return  self.next_scene

   
class gamescreen(Scene):
    def __init__(self, audio, letra, bomb, font):
        self.letra = letra
        self.next_scene=letra        
        self.audio = audio
        self.bomb = SpriteSheet.SpriteSheet(bomb) 
        self.font = font
        self.score_font = pygame.font.Font(
            '../shared_files/data/fonts/monogram_extended.ttf',
            70
        )
        self.player_skins = [
            pygame.image.load(
                '../shared_files/data/sprites/player01_skin.png'
            ).convert_alpha(),
            pygame.image.load(
                '../shared_files/data/sprites/player02_skin.png'
            ).convert_alpha()
        ]
        self.max_maps = 10
        self.actual_map = 0
        self.choosed_map = False
        self.initialized = False
        teleport_sprite = pygame.image.load(
            '../shared_files/data/sprites/teleport.png'
        ).convert_alpha()
        self.teleport_frames = [
            pygame.transform.scale(
                teleport_sprite.subsurface((frame * 64, 0, 64, 64)),
                (sizeBlocks, sizeBlocks)
            )
            for frame in range(8)
        ]
        self.teleport_frame = 0
        self.teleport_last_update = pygame.time.get_ticks()
        
        self.lastupdate = pygame.time.get_ticks()
        self.time_max = 60
        self.time_remaining = self.time_max
        self.time_after_explotionMax = 4
        self.time_after_explotion =  self.time_after_explotionMax        
        self.explosion_played = False
        self.text_time = font.render(str(self.time_remaining), True, 'white')
        self.load_maps()

    def start_random_game(self):
        self.actual_map = self.choose_playable_map()
        if self.initialized:
            self.load_map(self.actual_map)

    def choose_playable_map(self):
        available_maps = [
            index for index in self.playable_maps
            if index != self.actual_map
        ]
        if not available_maps:
            available_maps = self.playable_maps
        return random.choice(available_maps)

    def select_map(self, index):
        self.actual_map = index
        self.choosed_map = True
        if self.initialized:
            self.load_map(index)

    def load_map(self, index):
        self.actual_map = index
        self.fondo = self.maps[index-1][1]
        self.tiles = []
        self.teleports = []

        for raw, index_row in zip(self.maps[index-1][0], range(len(self.maps[index-1][0]))):
            for letter, index_letter in zip(raw, range(len(raw))):
                if letter == 'S':
                    self.tiles.append(bordered_block(
                        sizeBlocks*index_letter,
                        sizeBlocks*index_row,
                        sizeBlocks,
                        sizeBlocks,
                        4
                    ))
                elif letter == 'P':
                    self.teleports.append(pygame.Rect(
                        sizeBlocks * index_letter,
                        sizeBlocks * index_row,
                        sizeBlocks,
                        sizeBlocks
                    ))

        positionP1 = findPosition(self.maps[index-1][0], "1")
        positionP2 = findPosition(self.maps[index-1][0], "2")
        self.player1.respawn(positionP1[0], positionP1[1])
        self.player2.respawn(positionP2[0], positionP2[1])
        
    def initial_Set(self):
        #SpritesSheets
        sprite_sheet = pygame.image.load('../shared_files/data/sprites/player01_walking.png').convert_alpha()
        sprite_sheetB = pygame.image.load('../shared_files/data/sprites/player01_bomb.png').convert_alpha()
        sprite_sheetB_Activated = pygame.image.load('../shared_files/data/sprites/player01_bomb_Actived.png').convert_alpha()
        player1=(SpriteSheet.SpriteSheet(sprite_sheet),SpriteSheet.SpriteSheet(sprite_sheetB),SpriteSheet.SpriteSheet(sprite_sheetB_Activated))

        sprite_sheet2 = pygame.image.load('../shared_files/data/sprites/player02_walking.png').convert_alpha()
        sprite_sheet2B = pygame.image.load('../shared_files/data/sprites/player02_bomb.png').convert_alpha()
        sprite_sheet2B_Activated = pygame.image.load('../shared_files/data/sprites/player02_bomb_Actived.png').convert_alpha()
        player2=(SpriteSheet.SpriteSheet(sprite_sheet2), SpriteSheet.SpriteSheet(sprite_sheet2B),SpriteSheet.SpriteSheet(sprite_sheet2B_Activated))
        
        control1 = {"Left": pygame.K_a , "Right": pygame.K_d , "Up": pygame.K_w, "Down": pygame.K_s}
        control2 = {"Left": pygame.K_LEFT, "Right": pygame.K_RIGHT, "Up":  pygame.K_UP,"Down": pygame.K_DOWN}
        
        positionP1 = findPosition(self.maps[self.actual_map-1][0], "1")
        positionP2 = findPosition(self.maps[self.actual_map-1][0], "2")
        bomb = bool(random.getrandbits(1)) #define quien tiene la bomba
        self.player1 = Player(positionP1[0], positionP1[1], sizeBlocks, sizeBlocks*2, player1, control1, bomb)
        self.player2 = Player(positionP2[0], positionP2[1], sizeBlocks, sizeBlocks*2, player2, control2, not bomb)
        self.initialized = True

        if self.actual_map > 0:
            self.load_map(self.actual_map)
        else:
            self.change_map(self.maps)
    
    def change_map(self, maps):
        index = self.choose_playable_map()
        print("chossed map:", index)
        self.load_map(index)
        self.choosed_map = True
        
    def load_maps(self):
        self.maps = []
        self.playable_maps = []
        for n in range(1,self.max_maps+1,1): # cuenta de 1 a max_maps    
            with open('../shared_files/data/maps/map'+str(n)+'.txt') as archivo:
                level_map=archivo.readlines()
            img_mapa = pygame.image.load('../shared_files/data/maps/map'+str(n)+'.png').convert_alpha()
            self.maps.append((level_map, img_mapa))
            if any('S' in row for row in level_map):
                self.playable_maps.append(n)

        if not self.playable_maps:
            raise ValueError("No hay mapas con suelo disponibles para iniciar la partida.")
        
        
        
    def timecount(self):
        if (pygame.time.get_ticks()-self.lastupdate>1000):
            self.lastupdate = pygame.time.get_ticks()
            if self.time_remaining>0:                
                self.time_remaining -=1
                self.text_time = self.font.render(str(self.time_remaining), 0, 'white')
            elif(self.time_remaining==0): # Se acabo el tiempo
                self.time_after_explotion-=1
                self.player1.stopMove(True)
                self.player2.stopMove(True)
                self.player1.kaboom = True
                self.player2.kaboom = True
                if not self.explosion_played:
                    winner = (
                        self.player2 if self.player1.isbomb else self.player1
                    )
                    winner.score += 1
                    self.audio.play_explosion()
                    self.explosion_played = True
                # Ejecutar explosion
                if self.time_after_explotion ==0:
                    self.player1.stopMove(False)
                    self.player2.stopMove(False)
                    #Cambiar de escena
                    self.change_map(self.maps)
                    # Iniciar contadores de nuevo
                    self.time_after_explotion = self.time_after_explotionMax
                    self.time_remaining = self.time_max
                    self.explosion_played = False
                    
                    #Limpiar estados
                    self.player1.kaboom = False
                    self.player2.kaboom = False
                    self.player1.reset_frame = False
                    self.player2.reset_frame = False
    
    def show(self, screen, bomb):
        
        if not self.initialized:
            self.initial_Set()
            
        super().show(screen) # dibuja el fondo y el mapa

        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.teleport_last_update
        if elapsed >= 100:
            frames_elapsed = elapsed // 100
            self.teleport_frame = (
                self.teleport_frame + frames_elapsed
            ) % len(self.teleport_frames)
            self.teleport_last_update += frames_elapsed * 100
        for teleport in self.teleports:
            screen.blit(self.teleport_frames[self.teleport_frame], teleport)
        
        self.timecount() #update timer
        
        
        self.player2.move(self.player2.closest_object(self.tiles), self.teleports)
        self.player2.draw(screen,self.player1)
        
        self.player1.move(self.player1.closest_object(self.tiles), self.teleports)
        self.player1.draw(screen, self.player2)
        
        self.checkponchado()
        self.showbombacontador(screen, bomb)
        self.show_scores(screen)
    def showbombacontador(self, screen, bomb):
        
        screen.blit(self.bomb.animation(0, 200, 200, 0.32,'green', 10), (15,15))
        # The 0.32 scale make than (200,200) -> (64,64)
        #screen.blit(, (27,27))
        screen.blit(self.text_time, self.text_time.get_rect(center=(45, 49)))

    def show_scores(self, screen):
        players = (self.player1, self.player2)
        positions = (
            (
                sizeBlocks // 2,
                (numBlocksY - 3) * sizeBlocks + sizeBlocks // 2
            ),
            (
                (numBlocksX - 3) * sizeBlocks + sizeBlocks // 2,
                (numBlocksY - 3) * sizeBlocks + sizeBlocks // 2
            )
        )

        for index, (player, position) in enumerate(zip(players, positions)):
            skin = self.player_skins[index]
            counter_size = skin.get_width() + 4
            counter_rect = pygame.Rect(
                position,
                (counter_size, counter_size)
            )
            border_color = (
                'yellow'
                if player.score >= players[1 - index].score
                else 'red'
            )
            pygame.draw.rect(screen, border_color, counter_rect, 2)
            screen.blit(
                skin,
                (counter_rect.x + 2, counter_rect.y + 2)
            )

            score = self.score_font.render(str(player.score), True, 'white')
            if index == 0:
                score_center = (
                    counter_rect.x + 3 * counter_size // 2,
                    counter_rect.centery - 3
                )
            else:
                score_center = (
                    counter_rect.x - counter_size // 2,
                    counter_rect.centery - 3
                )
            screen.blit(score, score.get_rect(center=score_center))
        
    
    def checkponchado(self):
        """
        Revisa que los jugadores se hayan alejado lo suficiente para poder poncharse
        Parameters, modifica el estado bomba o no d elos jugadores
        ----------
        player1 : player
            .
        player2 : player
            .

        Returns
        -------
        None.

        """
        #print(player1.distance)
        if self.player1.distance > 80:
            self.player1.issepareted = True
            self.player2.issepareted = True
        if (self.player1.issepareted and self.player2.issepareted) and self.player1.player.colliderect(self.player2.player):
            # si ya se habian separado y ahora se estan tocando
            self.player1.isbomb = not self.player1.isbomb # Invierte estados si tiene o no la bomba
            self.player2.isbomb = not self.player1.isbomb # Es lo contrario de del player 1
            self.audio.play_button()
            self.player1.issepareted = False
            self.player2.issepareted = False
      
        
        
        




class titleScreen(Scene):
    def __init__(self, fondo, audio, letra, bomb):
        super().__init__(fondo, audio, letra)
        self.titleSfade=0
        self.last_update=pygame.time.get_ticks()
        self.showtext = True
        self.bomb = SpriteSheet.SpriteSheet(bomb)
        #cargar otras imagenes
    def show(self, screen, titleSTitle, titleSPlayer1, titleSPlayer2, keys, text):
        super().show(screen)        
        
        screen.blit(self.bomb.animation(0, 200, 200, 1,'green', 10), (660,20))
        
        screen.blit(titleSTitle,(0,0))
        screen.blit(titleSPlayer1,(-self.titleSfade*10,self.titleSfade*10))
        screen.blit(titleSPlayer2,(self.titleSfade*10,self.titleSfade*10))
        
        
        
        animation_cooldown=500 #milisegundos
        current_time=pygame.time.get_ticks() 
        if current_time-self.last_update>animation_cooldown: #its time to change             
            self.last_update=current_time
            self.showtext= not self.showtext
        # solo mostrar cada 500 segundos
        
        self.fade(keys)    
        
        if self.showtext: screen.blit(text, text.get_rect(center=(screen_size_x/2, screen_size_y*7/8)))
        
        
               
        
    def fade(self, keys):
        if(keys[pygame.K_SPACE] and self.titleSfade == 0):
             self.titleSfade = 1;
                      
        if( self.titleSfade != 0):
            self.titleSfade+=1
            self.showtext = False
        if(self.titleSfade >= 40): self.next_scene = 'I' 
 
class mainMenu(Scene):
    def __init__(self, fondo, audio, letra, fuente, bomb):
        super().__init__(fondo, audio, letra)
        self.jugar = textbutton('Jugar', fuente, self.audio)
        self.mapas = textbutton('Mapas', fuente, self.audio)
        self.credits = textbutton('Créditos', fuente, self.audio)
        self.howtoplay = textbutton('¿Cómo Jugar?', fuente, self.audio)
        self.salir = textbutton('Salir', fuente, self.audio)
        self.bomb = SpriteSheet.SpriteSheet(bomb)
        
                
        
        self.dyButtons = self.jugar.text.get_rect().height + 5;
        
    def show(self, screen, titleSTitle ):
        super().show(screen)
        screen.blit(self.bomb.animation(0, 200, 200, 1,'green', 10), (660,20))
        screen.blit(titleSTitle,(0,0))
        
        self.jugar.draw(screen, screen.get_width()/2, screen.get_height()/2+self.dyButtons*0) 
        self.mapas.draw(screen, screen.get_width()/2, screen.get_height()/2+self.dyButtons*1) 
        self.credits.draw(screen, screen.get_width()/2, screen.get_height()/2+self.dyButtons*2) 
        self.howtoplay.draw(screen, screen.get_width()/2, screen.get_height()/2+self.dyButtons*3) 
        self.salir.draw(screen, screen.get_width()/2, screen.get_height()/2+self.dyButtons*4) 
        
        # //'T' = TitleScreen / 'I' = Menu Inicio / 'G' = Juego / 'M' = Mapas / 'E' = Editor de Mapas / 'C' = Creditos / 'H' = ¿Cómo Jugar?
        if self.jugar.mouseClicked(): 
            self.next_scene = 'G' 
            self.jugar.clicked=False #Reseteo
            
        if self.mapas.mouseClicked(): 
            self.next_scene = 'M' 
            self.mapas.clicked=False #Reseteo
        
        if self.credits.mouseClicked(): 
            self.next_scene = 'C' 
            self.credits.clicked=False #Reseteo
            
        if self.howtoplay.mouseClicked(): 
            self.next_scene = 'H' 
            self.howtoplay.clicked=False #Reseteo
            
        if self.salir.mouseClicked(): 
            self.next_scene = 'E' 
            self.salir.clicked=False #Reseteo


class mapSelector(Scene):
    def __init__(self, fondo, audio, letra, font, game):
        super().__init__(fondo, audio, letra)
        self.font = font
        self.game = game
        self.selected_index = 0
        self.last_action = 0
        self.action_delay = 180
        self.maps = []
        for index in range(1, 11):
            image = pygame.image.load(
                '../shared_files/data/maps/map{0}.png'.format(index)
            ).convert_alpha()
            self.maps.append(image)

    def reset_for_entry(self):
        self.last_action = 0

    def draw_arrow_button(self, screen, rect, direction):
        mouse_over = rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, (53, 140, 66), rect, border_radius=2)
        pygame.draw.rect(
            screen,
            (255, 255, 255) if mouse_over else (150, 150, 150),
            rect,
            4 if mouse_over else 1,
            border_radius=2
        )

        center_x = rect.centerx
        center_y = rect.centery
        if direction == 'left':
            points = [
                (center_x + 18, center_y - 18),
                (center_x - 18, center_y),
                (center_x + 18, center_y + 18)
            ]
        else:
            points = [
                (center_x - 18, center_y - 18),
                (center_x + 18, center_y),
                (center_x - 18, center_y + 18)
            ]
        pygame.draw.polygon(screen, (255, 255, 255), points)

    def draw_edit_button(self, screen, rect):
        mouse_over = rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, (53, 140, 66), rect, border_radius=2)
        pygame.draw.rect(
            screen,
            (255, 255, 255) if mouse_over else (150, 150, 150),
            rect,
            4 if mouse_over else 1,
            border_radius=2
        )
        text = self.font.render("EDITAR", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=rect.center))

    def show(self, screen, mouse_click_up=False):
        super().show(screen)

        map_rect = pygame.Rect(3*sizeBlocks, 3*sizeBlocks//2,
                               (numBlocksX-6)*sizeBlocks, 15*sizeBlocks)
        pygame.draw.rect(screen, (53, 140, 66), map_rect)
        pygame.draw.rect(
            screen,
            (255, 255, 255) if map_rect.collidepoint(pygame.mouse.get_pos()) else (150, 150, 150),
            map_rect,
            4 if map_rect.collidepoint(pygame.mouse.get_pos()) else 1
        )
        map_image = pygame.transform.scale(
            self.maps[self.selected_index],
            (map_rect.width-4, map_rect.height-4)
        )
        screen.blit(map_image, (map_rect.x+2, map_rect.y+2))

        left_rect = pygame.Rect(sizeBlocks//2,
                                screen.get_height()/2-3*sizeBlocks//2,
                                2*sizeBlocks, 3*sizeBlocks)
        right_rect = pygame.Rect(screen.get_width()-5*sizeBlocks//2,
                                 screen.get_height()/2-3*sizeBlocks//2,
                                 2*sizeBlocks, 3*sizeBlocks)
        edit_rect = pygame.Rect(screen.get_width()-5*sizeBlocks//2,
                                screen.get_height()/2+2*sizeBlocks,
                                2*sizeBlocks, sizeBlocks)

        self.audio.hover('map_selector_map', map_rect.collidepoint(pygame.mouse.get_pos()))
        self.audio.hover('map_selector_left', left_rect.collidepoint(pygame.mouse.get_pos()))
        self.audio.hover('map_selector_right', right_rect.collidepoint(pygame.mouse.get_pos()))
        self.draw_arrow_button(screen, left_rect, 'left')
        self.draw_arrow_button(screen, right_rect, 'right')
        #self.draw_edit_button(screen, edit_rect)

        if not mouse_click_up:
            return

        current_time = pygame.time.get_ticks()
        if current_time-self.last_action < self.action_delay:
            return

        mouse_pos = pygame.mouse.get_pos()
        if left_rect.collidepoint(mouse_pos):
            self.selected_index = max(0, self.selected_index-1)
            self.last_action = current_time
        elif right_rect.collidepoint(mouse_pos):
            self.selected_index = min(9, self.selected_index+1)
            self.last_action = current_time
        elif map_rect.collidepoint(mouse_pos):
            self.game.select_map(self.selected_index+1)
            self.last_action = current_time
            self.next_scene = 'G'


class creditsScreen(Scene):
    def __init__(self, fondo, audio, letra, title_font, section_font, body_font):
        super().__init__(fondo, audio, letra)
        self.title_font = title_font
        self.section_font = section_font
        self.body_font = body_font

    def draw_multiline(self, screen, text, y, font, color):
        lines = text.split('\n')
        for index, line in enumerate(lines):
            rendered = font.render(line, True, color)
            screen.blit(rendered, rendered.get_rect(
                centerx=screen.get_width()/2,
                top=y + index*font.get_linesize()
            ))

    def show(self, screen):
        super().show(screen)

        title = self.title_font.render("CRÉDITOS", True, (0, 0, 0))
        screen.blit(title, title.get_rect(
            centerx=screen.get_width()/2,
            top=sizeBlocks/2
        ))

        section = (100, 100, 100)
        body = (0, 0, 0)

        self.draw_multiline(screen, "Programación", 2*sizeBlocks, self.section_font, section)
        self.draw_multiline(screen,
            "Sebastián García Angarita\nJuan Sebastian Guerrero Peña (Konat)",
            3*sizeBlocks, self.body_font, body)

        self.draw_multiline(screen, "Gráficos", 5*sizeBlocks, self.section_font, section)
        self.draw_multiline(screen,
            "Juan Sebastian Guerrero Peña (Konat)\nBayat Games bayat.itch.io",
            6*sizeBlocks, self.body_font, body)

        self.draw_multiline(screen, "Música", 8*sizeBlocks, self.section_font, section)
        self.draw_multiline(screen,
            "Fesliyan Studios music www.fesliyanstudios.com\nPatrick de Arteaga patrickdearteaga.com",
            9*sizeBlocks, self.body_font, body)

        self.draw_multiline(screen, "Efectos Sonoros", 11*sizeBlocks, self.section_font, section)
        self.draw_multiline(screen,
            "Partners in Rhyme www.PartnersInRhyme.com\nFree Sound Effects www.freesoundeffects.com",
            12*sizeBlocks, self.body_font, body)

        self.draw_multiline(screen, "Agradecimientos", 14*sizeBlocks, self.section_font, section)
        self.draw_multiline(screen,
            "Alex Julián Mantilla Ríos - Tutor de la Universidad Industrial de Santander\n"
            "Camilo Eduardo Rojas - Profesor de la Universidad Industrial de Santander",
            15*sizeBlocks, self.body_font, body)
