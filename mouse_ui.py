import pygame
import threading
import os
# Flag to control the Pygame window loop
running = True



def main_window():
    global running
    # Initialize Pygame
    clock = pygame.time.Clock()
    pygame.init()
    
    # Set up the display
    pygame.display.set_caption("Virtual Mouse Instruction Window")
    icon = pygame.image.load(os.path.join("assets/main_win.png"))
    pygame.display.set_icon(icon)
    
    background = pygame.image.load('assets/Gesture_info_advanced.png')
    screen = pygame.display.set_mode((background.get_width(), background.get_height()))
    screen.blit(background, (0, 0))
    pygame.display.update()
    
    # Defining button properties
    button_color = (200, 200, 200)
    outline_color = (0, 0, 0)
    button_rect = pygame.Rect(820, 610, 180, 80)
    
    # Defining button parameters
    font = pygame.font.Font(None, 25)
    button_text = font.render("Open Manual", True, (0, 0, 0))
    
    
    # Main loop
    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            mouse_pos = pygame.mouse.get_pos()
            if button_rect.collidepoint(mouse_pos):
                 cursor = pygame.cursors.tri_left
            else:
                cursor = pygame.cursors.arrow
            pygame.mouse.set_cursor(*cursor)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if button_rect.collidepoint(mouse_pos):
                    open_file("VMAManual.pdf")
        # Draw outline
        pygame.draw.rect(screen, outline_color, button_rect, 7)
        # Draw button background
        pygame.draw.rect(screen, button_color, button_rect)
        
        text_rect = button_text.get_rect(center=button_rect.center)
        screen.blit(button_text, text_rect)
        pygame.display.flip()
    pygame.quit()

def open_file(file_path):
    os.startfile(file_path)

def start_main_window():
    pygame_thread = threading.Thread(target=main_window)
    pygame_thread.start()


def close_main_window():
    global running
    running = False
