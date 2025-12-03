import cv2
import mediapipe as mp
import numpy as np


class HandGestureDetector:
    """Détecte et reconnaît les gestes de la main pour identifier les chiffres 0-10"""
    
    def __init__(self, max_hands=2, detection_confidence=0.7, tracking_confidence=0.7):
        """
        Initialise le détecteur de gestes
        
        Args:
            max_hands: Nombre maximum de mains à détecter
            detection_confidence: Seuil de confiance pour la détection
            tracking_confidence: Seuil de confiance pour le suivi
        """
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # IDs des landmarks pour chaque doigt (tip = bout du doigt)
        self.finger_tips = [4, 8, 12, 16, 20]  # Pouce, Index, Majeur, Annulaire, Auriculaire
        self.finger_pips = [2, 6, 10, 14, 18]  # Points de référence pour chaque doigt
        
        self.last_digit = None
        self.stability_counter = 0
        self.stability_threshold = 5  # Nombre de frames pour stabiliser la détection
        
    def detect_hands(self, frame):
        """
        Détecte les mains dans l'image
        
        Args:
            frame: Image BGR de OpenCV
            
        Returns:
            results: Résultats de la détection MediaPipe
            frame_rgb: Image convertie en RGB
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        return results, frame_rgb
    
    def count_fingers(self, hand_landmarks, handedness):
        """
        Compte le nombre de doigts levés
        
        Args:
            hand_landmarks: Landmarks de la main détectée
            handedness: Information sur la main (gauche/droite)
            
        Returns:
            int: Nombre de doigts levés (0-5)
        """
        fingers_up = []
        
        # Déterminer si c'est la main gauche ou droite
        is_right_hand = handedness.classification[0].label == "Right"
        
        # Vérifier le pouce (logique différente car il bouge horizontalement)
        thumb_tip = hand_landmarks.landmark[self.finger_tips[0]]
        thumb_pip = hand_landmarks.landmark[self.finger_pips[0]]
        
        if is_right_hand:
            # Pour la main droite, le pouce est levé si tip.x < pip.x
            fingers_up.append(1 if thumb_tip.x < thumb_pip.x else 0)
        else:
            # Pour la main gauche, le pouce est levé si tip.x > pip.x
            fingers_up.append(1 if thumb_tip.x > thumb_pip.x else 0)
        
        # Vérifier les autres doigts (index, majeur, annulaire, auriculaire)
        for i in range(1, 5):
            tip = hand_landmarks.landmark[self.finger_tips[i]]
            pip = hand_landmarks.landmark[self.finger_pips[i]]
            
            # Un doigt est levé si le bout (tip) est plus haut que le pip
            # (Y plus petit car l'origine est en haut à gauche)
            fingers_up.append(1 if tip.y < pip.y else 0)
        
        return sum(fingers_up)
    
    def recognize_digit(self, frame, results):
        """
        Reconnaît le chiffre basé sur les gestes détectés
        
        Args:
            frame: Image BGR de OpenCV
            results: Résultats de la détection MediaPipe
            
        Returns:
            int or None: Chiffre reconnu (0-10) ou None si aucune détection stable
        """
        if not results.multi_hand_landmarks:
            self.stability_counter = 0
            self.last_digit = None
            return None
        
        total_fingers = 0
        
        # Compter les doigts pour chaque main détectée
        for idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            handedness = results.multi_handedness[idx]
            fingers = self.count_fingers(hand_landmarks, handedness)
            total_fingers += fingers
        
        # Limiter à 10 maximum
        total_fingers = min(total_fingers, 10)
        
        # Stabilisation: le chiffre doit être détecté plusieurs frames consécutives
        if total_fingers == self.last_digit:
            self.stability_counter += 1
        else:
            self.stability_counter = 0
            self.last_digit = total_fingers
        
        # Retourner le chiffre seulement si stable
        if self.stability_counter >= self.stability_threshold:
            return total_fingers
        
        return None
    
    def draw_landmarks(self, frame, results):
        """
        Dessine les landmarks des mains sur l'image
        
        Args:
            frame: Image BGR de OpenCV
            results: Résultats de la détection MediaPipe
        """
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
    
    def close(self):
        """Libère les ressources"""
        self.hands.close()
