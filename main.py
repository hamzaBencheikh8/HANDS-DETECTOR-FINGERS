import cv2
import time
from hand_gesture_detector import HandGestureDetector
from ui_overlay import draw_info_panel, draw_instructions, draw_status_indicator


def main():
    """Point d'entrée principal de l'application de reconnaissance de gestes"""
    
    print("=" * 60)
    print("SYSTÈME DE RECONNAISSANCE DE CHIFFRES PAR GESTES")
    print("=" * 60)
    print("\nInitialisation de la webcam...")
    
    # Initialiser la webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ ERREUR: Impossible d'ouvrir la webcam!")
        print("Veuillez vérifier que:")
        print("  - Votre webcam est connectée")
        print("  - Aucune autre application n'utilise la webcam")
        return
    
    # Configurer la résolution (720p pour de meilleures performances)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    print("✓ Webcam initialisée avec succès!")
    print("\nInitialisation du détecteur de gestes...")
    
    # Initialiser le détecteur de gestes
    detector = HandGestureDetector(max_hands=2, detection_confidence=0.7)
    
    print("✓ Détecteur MediaPipe prêt!")
    print("\n" + "=" * 60)
    print("APPLICATION LANCÉE")
    print("=" * 60)
    print("\nMontrez vos doigts devant la caméra pour afficher un chiffre!")
    print("Appuyez sur 'Q' pour quitter\n")
    
    # Variables pour le calcul du FPS
    prev_time = time.time()
    fps = 0
    
    # Nom de la fenêtre
    window_name = "Reconnaissance de Chiffres - Main"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    
    try:
        while True:
            # Lire une frame de la webcam
            ret, frame = cap.read()
            
            if not ret:
                print("❌ Erreur lors de la lecture de la frame")
                break
            
            # Miroir horizontal pour une meilleure expérience utilisateur
            frame = cv2.flip(frame, 1)
            
            # Calculer le FPS
            current_time = time.time()
            fps = 1 / (current_time - prev_time) if (current_time - prev_time) > 0 else 0
            prev_time = current_time
            
            # Détecter les mains
            results, _ = detector.detect_hands(frame)
            
            # Reconnaître le chiffre
            digit = detector.recognize_digit(frame, results)
            
            # Dessiner les landmarks des mains
            detector.draw_landmarks(frame, results)
            
            # Dessiner les overlays UI
            has_hand = results.multi_hand_landmarks is not None
            draw_status_indicator(frame, has_hand)
            draw_info_panel(frame, digit, fps)
            draw_instructions(frame)
            
            # Afficher le nombre de mains détectées dans le terminal (pour debug)
            if has_hand:
                num_hands = len(results.multi_hand_landmarks)
                if digit is not None:
                    print(f"\r✋ {num_hands} main(s) détectée(s) | Chiffre: {digit} | FPS: {int(fps)}", end="")
            
            # Afficher la frame
            cv2.imshow(window_name, frame)
            
            # Gérer les touches clavier
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == ord('Q'):
                print("\n\n🛑 Arrêt de l'application...")
                break
            elif key == ord('r') or key == ord('R'):
                print("\n🔄 Réinitialisation du détecteur...")
                detector.stability_counter = 0
                detector.last_digit = None
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Interruption détectée (Ctrl+C)")
    
    except Exception as e:
        print(f"\n❌ ERREUR: {str(e)}")
    
    finally:
        # Nettoyage
        print("Libération des ressources...")
        cap.release()
        cv2.destroyAllWindows()
        detector.close()
        print("✓ Application fermée proprement")
        print("\n" + "=" * 60)
        print("Merci d'avoir utilisé le système de reconnaissance!")
        print("=" * 60)


if __name__ == "__main__":
    main()
