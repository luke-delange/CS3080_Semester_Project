import pygame
import random
pygame.init()

clock = pygame.time.Clock()
fps = 60

screen_width = 700
screen_height = 700

screen = pygame.display.set_mode((screen_width, screen_height))

#IMAGES

background = pygame.image.load("Background.png").convert()
ground = pygame.image.load("Ground.png").convert_alpha()
button = pygame.image.load("restart.png").convert_alpha()

#font 
font = pygame.font.SysFont('Bauhaus 93', 60)
white = (255, 255, 255)

#game variables
running = True
ground_movement = 0
ground_speed = 4
flying = False
game_over = False
pipe_gap = 150
pipe_frequency = 1500
last_pipe = pygame.time.get_ticks() - pipe_frequency
score = 0
pass_pipe = False
highscore = 0
reset_delay = 500
last_increase = 0
difficulty_timer = 0



#text function
def draw_text(text, font, text_color, x, y):
    img = font.render(text, True, text_color)
    screen.blit(img, (x, y))

#resett funnction

def reset_game():
    pipe_group.empty()
    flappy.rect.x = 100
    flappy.rect.y = int(screen_height / 2)
    score = 0
    return score

def increase_difficulty(score, ground_speed, last_increase):
    if score % 5 == 0 and score != 0 and score != last_increase:
        ground_speed *= 1.1
        last_increase = score
        return ground_speed, last_increase, True
    return ground_speed, last_increase, False

class Bird(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        self.index = 0
        self.counter = 0
        for num in range(1, 4):
            birds = pygame.image.load(f"bird{num}.png")
            self.images.append(birds)
        self.image = self.images[self.index]
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.velocity = 0
        self.click = False

    def update(self):
        
        if flying == True:
            #gravity
            self.velocity += 0.5

            if self.velocity > 20:
                self.velocity = 20
            if self.rect.bottom < (screen_height - ground.get_height()):
                self.rect.y += int(self.velocity)
        if game_over == False:

            #jumping

            if pygame.mouse.get_pressed()[0] == 1 and self.click == False:
                self.click = True
                self.velocity = -10
            if pygame.mouse.get_pressed()[0] == 0:
                self.click = False


            #animating bird
            self.counter += 1
            flap_cooldown = 5

            if self.counter > flap_cooldown:
                self.counter = 0
                self.index += 1
                if self.index >= len(self.images):
                    self.index = 0
            self.image = self.images[self.index]

            self.image = pygame.transform.rotate(self.images[self.index], self.velocity * -2)
        else:
            self.image = pygame.transform.rotate(self.images[self.index], -90)

class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, position):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("pipe.png")
        self.rect = self.image.get_rect()

        if position == 1:
            self.image = pygame.transform.flip(self.image, False, True)
            self.rect.bottomleft = [x, y - int(pipe_gap / 2)]
        else:    
            self.rect.topleft = [x, y + int(pipe_gap / 2)]
    def update(self):
        self.rect.x -= ground_speed
        if self.rect.right < 0:
            self.kill()

class Button():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

    def draw(self):
        action = False

        #mouse positionn
        position = pygame.mouse.get_pos()

        #if mouse over button

        if self.rect.collidepoint(position):
            if pygame.mouse.get_pressed()[0] == 1:
                action = True
        #draing button
        screen.blit(self.image, (self.rect.x, self.rect.y))
        return action




#makinng bird
bird_group = pygame.sprite.Group()
flappy = Bird(100, int(screen_height / 2))
bird_group.add(flappy)

#making pipes
pipe_group = pygame.sprite.Group()

#scaling 

bird_group.draw(screen)
background = pygame.transform.scale(background, (screen_width, screen_height))
ground = ground.subsurface((10,0, ground.get_width() - 10, ground.get_height()))
ground = pygame.transform.scale(ground, (screen_width, ground.get_height()))


pygame.display.set_caption("Flappy bird")

#restart button

button = Button(screen_width / 2 - 50, screen_height / 2 - 100, button)



while running:
    #printing images
    screen.blit(background, (0,0))

    #draw bird
    bird_group.draw(screen)
    bird_group.update()

    #drawing pipe
    pipe_group.draw(screen)


    # draw two grounds
    screen.blit(ground, (ground_movement, screen_height - ground.get_height()))
    screen.blit(ground, (ground_movement + ground.get_width(), screen_height - ground.get_height()))

    #score
    if len(pipe_group) > 0:
        if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.left\
            and bird_group.sprites()[0].rect.right < pipe_group.sprites()[0].rect.right\
            and pass_pipe == False:
            pass_pipe = True
        if pass_pipe == True:
            if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.right:
                score += 1
                pass_pipe = False

                ground_speed, last_increase, show_text = increase_difficulty(score, ground_speed, last_increase)

                if show_text:
                    difficulty_timer = pygame.time.get_ticks()

    draw_text(str(score), font, white, int(screen_width / 2), 20 )
    
    if pygame.time.get_ticks() - difficulty_timer < 1000 and difficulty_timer != 0:
        draw_text("Increase Difficulty", font, white, int(screen_width / 2) - 250, 100)

    
    #click to start
    if game_over == False and flying == False:
        draw_text("Click to begin", font, white, int(screen_width / 2) - 175, 100)


    #pipe colision
    if pygame.sprite.groupcollide(bird_group, pipe_group, False , False) or flappy.rect.top < 0:
        game_over = True

    #bird on ground check
    if flappy.rect.bottom >= (screen_height - ground.get_height()):
        game_over = True
        flying = False


    #scrolling
    if game_over == False and flying == True:
        #generating pipes
        time_now = pygame.time.get_ticks()
        if time_now - last_pipe > pipe_frequency:
            pipe_height = random.randint(-200, 100)
            bottom_pipe = Pipe(screen_width, int(screen_height / 2) + pipe_height, -1)
            top_pipe = Pipe(screen_width, int(screen_height / 2) + pipe_height, 1)
            pipe_group.add(bottom_pipe)
            pipe_group.add(top_pipe)         
            last_pipe = time_now   

        #ground movement 
        ground_movement -= ground_speed
        if ground_movement <= -ground.get_width():
            ground_movement = 0

        pipe_group.update()

    
    
    #check for game over
    if game_over == True:
        
        #check fo highscore
        if score > highscore:
            highscore = score
        
        draw_text("High score: " + str(highscore), font, white, 200, 100)

        #reset game with a delay
        if button.draw() == True:
            game_over = False
            score = reset_game()
            reset_time = pygame.time.get_ticks()
            flying = False
            ground_speed = 4
            last_increase = 0




    #events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and flying == False and game_over == False:
            flying = True
        
        
        
    
    #game updating
    pygame.display.flip()
    clock.tick(fps)

pygame.quit()
