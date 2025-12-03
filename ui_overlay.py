import cv2
import numpy as np


def draw_info_panel(frame, digit, fps):
    """
    Dessine un panneau d'information moderne avec le chiffre reconnu
    
    Args:
        frame: Image BGR de OpenCV
        digit: Chiffre reconnu (0-10) ou None
        fps: Frames par seconde
    """
    height, width = frame.shape[:2]
    
    # Créer un panneau semi-transparent en haut à droite
    panel_width = 300
    panel_height = 200
    overlay = frame.copy()
    
    # Position du panneau
    x1, y1 = width - panel_width - 20, 20
    x2, y2 = width - 20, panel_height + 20
    
    # Fond avec dégradé (effet glassmorphism)
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (40, 40, 40), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    
    # Bordure colorée
    border_color = (147, 112, 219) if digit is not None else (100, 100, 100)  # Violet ou gris
    cv2.rectangle(frame, (x1, y1), (x2, y2), border_color, 3)
    
    # Titre
    cv2.putText(frame, "CHIFFRE DETECTE", (x1 + 20, y1 + 40),
                cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 2)
    
    # Afficher le chiffre reconnu
    if digit is not None:
        # Grand affichage du chiffre avec effet de glow
        digit_text = str(digit)
        text_size = cv2.getTextSize(digit_text, cv2.FONT_HERSHEY_DUPLEX, 3, 4)[0]
        text_x = x1 + (panel_width - text_size[0]) // 2
        text_y = y1 + 120
        
        # Effet glow (ombre colorée)
        for offset in range(3, 0, -1):
            alpha = 0.3 / offset
            cv2.putText(frame, digit_text, (text_x, text_y),
                       cv2.FONT_HERSHEY_DUPLEX, 3, (255, 215, 0), 4 + offset)
        
        # Texte principal
        cv2.putText(frame, digit_text, (text_x, text_y),
                   cv2.FONT_HERSHEY_DUPLEX, 3, (255, 215, 0), 4)  # Or
    else:
        # Message d'attente
        cv2.putText(frame, "En attente...", (x1 + 60, y1 + 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)
    
    # FPS en bas du panneau
    fps_text = f"FPS: {int(fps)}"
    cv2.putText(frame, fps_text, (x1 + 20, y2 - 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 255, 100), 1)


def draw_instructions(frame):
    """
    Dessine les instructions pour l'utilisateur
    
    Args:
        frame: Image BGR de OpenCV
    """
    height, width = frame.shape[:2]
    
    # Panneau d'instructions en bas
    overlay = frame.copy()
    panel_height = 120
    
    # Fond semi-transparent
    cv2.rectangle(overlay, (0, height - panel_height), (width, height), (30, 30, 30), -1)
    cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
    
    # Bordure supérieure colorée
    cv2.line(frame, (0, height - panel_height), (width, height - panel_height), 
             (0, 255, 255), 3)
    
    # Instructions
    instructions = [
        "INSTRUCTIONS:",
        "Montrez vos doigts pour afficher un chiffre (0-10)",
        "Utilisez une ou deux mains pour les chiffres 6-10",
        "Appuyez sur 'Q' pour quitter"
    ]
    
    y_offset = height - panel_height + 20
    for i, instruction in enumerate(instructions):
        color = (0, 255, 255) if i == 0 else (255, 255, 255)
        font_scale = 0.6 if i == 0 else 0.5
        thickness = 2 if i == 0 else 1
        
        cv2.putText(frame, instruction, (20, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)
        y_offset += 25


def draw_status_indicator(frame, has_hand_detected):
    """
    Dessine un indicateur de statut de détection
    
    Args:
        frame: Image BGR de OpenCV
        has_hand_detected: Boolean indiquant si une main est détectée
    """
    # Indicateur en haut à gauche
    radius = 12
    center = (30, 30)
    
    if has_hand_detected:
        # Vert si main détectée
        color = (0, 255, 0)
        text = "MAIN DETECTEE"
    else:
        # Rouge si aucune main
        color = (0, 0, 255)
        text = "AUCUNE MAIN"
    
    # Cercle avec effet de glow
    cv2.circle(frame, center, radius + 5, color, 2)
    cv2.circle(frame, center, radius, color, -1)
    
    # Texte de statut
    cv2.putText(frame, text, (50, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)


def draw_grid(frame):
    """
    Dessine une grille subtile pour améliorer l'esthétique
    
    Args:
        frame: Image BGR de OpenCV
    """
    height, width = frame.shape[:2]
    
    # Lignes verticales
    for x in range(0, width, 100):
        cv2.line(frame, (x, 0), (x, height), (50, 50, 50), 1)
    
    # Lignes horizontales
    for y in range(0, height, 100):
        cv2.line(frame, (0, y), (width, y), (50, 50, 50), 1)
