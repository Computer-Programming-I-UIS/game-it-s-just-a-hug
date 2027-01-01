# -*- coding: utf-8 -*-
"""
Created on Tue Mar 14 10:15:38 2023

@author: User
"""
import pygame
import numpy as np
import random
# Blocks
# Tamaño de los Bloques
sizeBlocks = 32
# Cantidad de Bloques
numBlocksX = 35
numBlocksY = 18

screen_size_x = sizeBlocks * numBlocksX
screen_size_y = sizeBlocks * numBlocksY

general_speed = 4


class Player:
    def __init__(self, left, top, width, height, spriteimage, control, isbomb):
        
        self.isbomb =isbomb
        self.kaboom = False
        self.issepareted = True
        self.score = 0
        
        
        self.control = control
        self.player = pygame.Rect(left, top, width, height)
        self.color = 'red'
        
        self.stopmove=False
        self.reset_frame = False
        self.port = False

        self.x_acceleration = 0
        self.y_acceleration = 1

        self.x_speed = 0
        self.y_speed = 0
        
        #direcciones bloqueadas
        self.direcctions = {"Up": False, "Down": False, "Left": False, "Right": False}
        
        ##Sprites
        self.player_animation={}
        
        self.player_animation['ToRight'] = [spriteimage[0].get_image(step, 0, 64, 64, 1, 'green')  for step in range(10)] #guarda en un diccionario los sprites enlistados a la derecha
        self.player_animation['ToLeft']  = [spriteimage[0].get_image(step, 1, 64, 64, 1, 'green')  for step in range(10)] #guarda en un diccionario los sprites enlistados a la izquierda
        
        self.player_animation['ToRightB'] = [spriteimage[1].get_image(step, 0, 64, 64, 1, 'green')  for step in range(10)] #guarda en un diccionario los sprites enlistados a la derecha
        self.player_animation['ToLeftB']  = [spriteimage[1].get_image(step, 1, 64, 64, 1, 'green')  for step in range(10)] #guarda en un diccionario los sprites enlistados a la izquierda
        
        self.player_animation['kaboomRight'] = [spriteimage[2].get_image(step, 0, 64, 64, 1, 'green')  for step in range(10)]
        self.player_animation['kaboomLeft'] = [spriteimage[2].get_image(step, 1, 64, 64, 1, 'green')  for step in range(10)]
        
        self.Last_State=True # True is right, False is left
        self.last_update=pygame.time.get_ticks()
        self.frame=0
    
    
    def Reset_frame(self):
        if self.reset_frame == False:            
            self.frame = 0
            self.reset_frame=True
    
    def frame_update(self):
        # manipulador de frames
        animation_cooldown=100
        current_time=pygame.time.get_ticks()     
        if current_time-self.last_update>animation_cooldown: #its time to change frame
            self.frame+=1
            self.last_update=current_time
            if self.frame>=10:
                self.frame=0
    def Kaboom(self):
        self.Reset_frame()
        animation_cooldown=100
        current_time=pygame.time.get_ticks()     
        if current_time-self.last_update>animation_cooldown: #its time to change frame
            self.frame+=1
            self.last_update=current_time
            if self.frame>=10:
                self.frame=9
    def respawn(self, left, top):
        # Reposicion al jugador para la siguiente ronda
        self.player.left = left
        self.player.top = top
        self.port = False
        
        
    def draw(self, screen, otherplayer):
        
        if self.kaboom and self.isbomb:            
            self.Kaboom()
            if self.Last_State:
                frames = self.player_animation['kaboomRight'][self.frame]
            else:
                frames =self.player_animation['kaboomLeft'][self.frame]
            screen.blit(frames, (self.player.left-16,self.player.top))
            return
        
        animation={}
        self.frame_update()
        self.distance = np.sqrt((self.player.centerx-otherplayer.player.centerx)**2+(self.player.centery-otherplayer.player.centery)**2) #pitagoras
        
        
        
        if self.isbomb:
            animation["ToRight"]=self.player_animation['ToRightB']
            animation["ToLeft"]=self.player_animation['ToLeftB']
        else:
            animation["ToRight"]=self.player_animation['ToRight']
            animation["ToLeft"]=self.player_animation['ToLeft']
        
        #pygame.draw.rect(screen, (self.color), self.player)
        
        if self.x_speed>0 and not self.direcctions["Right"]:
            frames = animation['ToRight'][self.frame]
            self.Last_State=True
        elif self.x_speed<0 and not self.direcctions["Left"]:
            frames = animation['ToLeft'][self.frame]
            self.Last_State=False
        else: 
            if self.Last_State:
                frames = animation['ToRight'][0]
            else:
                frames =animation['ToLeft'][0]
                
        
            
        
        screen.blit(frames, (self.player.left-16,self.player.top))
    def stopMove(self, status): 
        self.stopmove = status
        
    def move(self, bloques, teleports=()):
        
        if self.stopmove:
            return
            
        
        self.check_keys()
        # Keys: controls: (izquierda, derecha, arriba, abajo)

        # Definir el desplazamiento que va a tener el jugador en cada eje
        if self.keys[self.control["Right"]] and self.keys[self.control["Left"]]:
            # Si presiona izquierda y derecha al mismo tiempo no mover
            self.x_speed = 0
        elif (
            self.keys[self.control["Right"]] and not self.direcctions["Right"]
        ):  # Mover a la derecha
            self.x_speed = general_speed
        elif (
            self.keys[self.control["Left"]] and not self.direcctions["Left"]
        ):  # Mover a la izquierda
            self.x_speed = -general_speed
        else:
            self.x_speed = 0

        if (
            self.keys[self.control["Up"]]
            and not self.direcctions["Up"]
            and self.direcctions["Down"]
        ):  # Saltar
            self.y_speed = round(-3.5 * general_speed)
        elif not self.direcctions["Down"]:  # Caer
            if self.y_speed < 15:  # Limite de velocidad de caida
                self.y_speed += self.y_acceleration
        else:
            self.y_speed = 0

        self.check_teleports(teleports)

        # # Intentar mover al jugador lo máximo posible
        # player_shadow = self.player.move(self.player.left + self.x_speed, self.player.top + self.y_speed)
        # if not Player.check_collisions(player_shadow, bloques):
        #     self.player.move_ip(self.player.left + self.x_speed, self.player.top + self.y_speed)
        #     return
        if False:
            pass
        else:  # De lo contrario entonces mueve poco a poco
            sign = lambda a: 1 if a > 0 else -1 if a < 0 else 0

            self.direcctions = {
                "Up": False,
                "Down": False,
                "Left": False,
                "Right": False,
            }
            player_shadow = self.player.copy()

            # Mover shadow en x
            for _ in range(abs(self.x_speed)):
                player_shadow.left += sign(self.x_speed)
                if (
                    Player.check_collisions(player_shadow, bloques)
                    or (sign(self.x_speed) == 1 and self.player.right >= screen_size_x)
                    or (sign(self.x_speed) == -1 and self.player.left <= 0)
                ):
                    player_shadow.left -= sign(
                        self.x_speed
                    )  # Revierte el desplazamiento
                    if sign(self.x_speed) == 1:
                        self.direcctions["Right"] = True
                    elif sign(self.x_speed) == -1:
                        self.direcctions["Left"] = True
                    break

            # Mover shadow en y
            for _ in range(abs(self.y_speed)):
                player_shadow.top += sign(self.y_speed)
                if (
                    Player.check_collisions(player_shadow, bloques)
                    or (sign(self.y_speed) == 1 and self.player.bottom >= screen_size_y)
                    or (sign(self.y_speed) == -1 and self.player.top <= 0)
                ):
                    player_shadow.top -= sign(
                        self.y_speed
                    )  # Revierte el desplazamiento
                    if sign(self.y_speed) == 1:
                        self.direcctions["Down"] = True
                    elif sign(self.y_speed) == -1:
                        self.direcctions["Up"] = True
                        self.y_speed = 0
                    break

            # Mover jugador
            self.player.left = player_shadow.left
            self.player.top = player_shadow.top

    def check_teleports(self, teleports):
        if not teleports:
            self.port = False
            return

        if self.port:
            teleport_distance = sizeBlocks * 2
            if not any(
                (self.player.left - teleport.left) ** 2
                + (self.player.top - teleport.top) ** 2
                < teleport_distance ** 2
                for teleport in teleports
            ):
                self.port = False
            return

        source = next(
            (teleport for teleport in teleports
             if self.player.colliderect(teleport)),
            None
        )
        if source is None:
            return

        destinations = [teleport for teleport in teleports if teleport is not source]
        if not destinations:
            return

        destination = random.choice(destinations)
        self.player.topleft = destination.topleft
        self.x_speed = 0
        self.y_speed = 0
        self.port = True

    def check_keys(self):
        self.keys = pygame.key.get_pressed()

        # if keys[pygame.K_UP]:
        #     print("up pressed")
        # else:
        #     print ("up not pressed")

        # if keys[self.control["Left"]]:
        #     print("a pressed")
        # else:
        #    print ("a not pressed")

    def check_collisions(player_shadow, bloques):
        """
        Parameters
        ----------
        bloques : List of blocks close
            Revisa si los bloques cercanos tienen alguna colision con el jugador.
            Modifica un diccionario que dice hacia donde puede o no moverse el jugador

        Returns
        -------
        Boolean

        """
        for bloque in bloques:
            if player_shadow.colliderect(bloque.block):
                return True
        return False

    def closest_object(self, list_objets):
        """
        Esta funcion calcula la lista de objetos que estan cerca

        Parameters
        ----------
        list_objets : list
            lista de todos los objetos en pantalla.

        Returns
        -------
        close_objects : list
            lista de los objetos cercanos.

        """
        close_objects = []
        for obj in list_objets:

            if (
                abs(obj.x - self.player.centerx) < sizeBlocks * 2
                and abs(obj.y - self.player.centery) < sizeBlocks * 2
            ):
                # Si el objeto esta a menos distancia de bloque de distancia
                close_objects.append(obj)
                obj.change_color('blue')
            else:
                obj.change_color('green')

        # print (len(close_objects), "objects close")
        return close_objects
