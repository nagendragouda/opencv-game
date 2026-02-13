import os
import cv2
import numpy as np
import traceback

# Disable TensorFlow oneDNN optimizations to suppress warnings
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
from toss import TossManager
from gameplay import GameplayManager
from gui import GameGUI
from utils import load_config


def main():
    print("Starting hand_cricket_game...")
    config = load_config()

    # Allow restarting the whole match when a draw occurs
    while True:
        gui = None
        toss_manager = None
        gameplay_manager = None
        try:
            print("Initializing GUI and managers...")
            gui = GameGUI()
            toss_manager = TossManager()
            gameplay_manager = GameplayManager()
            print("Initialization complete. Performing toss...")

            # Toss phase
            winner, choice = toss_manager.perform_toss()
            if winner is None:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                if gui:
                    gui.display_frame(frame, text="Toss was not completed.", details=["Press 'q' to quit."])
                    cv2.waitKey(2000)
                if toss_manager:
                    toss_manager.release_camera()
                if gui:
                    gui.close()
                return

            # Show toss result in Game Info window only
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            gui.display_frame(
                frame,
                text=None,
                details=[
                    f"Toss Result:",
                    f"{winner} won the toss.",
                    f"Choice: {choice.upper()} (Who chooses: {winner})",
                    "Starting game..."
                ]
            )
            cv2.waitKey(2000)

            # Batting/Bowling phase
            if winner == 'Player':
                player_batting = (choice == 'bat')
            elif winner == 'Computer':
                player_batting = (choice != 'bat')
            else:
                player_batting = True  # default

            # First innings
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            gui.display_frame(frame, text="First Innings", details=[f"Player is {'batting' if player_batting else 'bowling'}.", "Show runs gesture to play."])
            cv2.waitKey(1000)
            player_score, computer_score = gameplay_manager.play_innings(gui=gui, batting=player_batting)

            # End of first innings - show scores in GUI
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            gui.display_frame(frame, text="End of First Innings", score=player_score, details=[f"Player Score: {player_score}", f"Computer Score: {computer_score}", "Next: Swap roles!"])
            cv2.waitKey(2000)

            # Swap roles for second innings
            player_batting = not player_batting
            # Compute chase target: batting side needs to exceed the opponent's score
            # If player was batting first, player_score is player's first-innings total.
            # The chasing side needs target = opponent_score + 1
            if player_batting:
                # player is batting in second innings -> chasing computer_score
                target = computer_score + 1
            else:
                target = player_score + 1

            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            gui.display_frame(frame, text="Second Innings", details=[f"Player is {'batting' if player_batting else 'bowling'}.", f"Target to chase: {target}", "Show runs gesture to play."])
            cv2.waitKey(1000)
            second_player_score, second_computer_score = gameplay_manager.play_innings(gui=gui, batting=player_batting, target=target)

            # End of second innings - show scores in GUI
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            total_player = player_score + second_player_score
            total_computer = computer_score + second_computer_score
            gui.display_frame(frame, text="End of Second Innings", score=total_player, details=[f"Player Total: {total_player}", f"Computer Total: {total_computer}"])
            cv2.waitKey(2000)

            # Determine match result by summing player and computer scores across both innings

            if total_player > total_computer:
                result = "Player wins!"
            elif total_computer > total_player:
                result = "Computer wins!"
            else:
                result = "Match Draw!"

            # Show final scores and match result in GUI
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            gui.display_frame(frame, text="Final Score", details=[
                f"Player Total: {total_player}",
                f"Computer Total: {total_computer}",
                "",
                result,
                "Press 'r' to play again or 'q' to quit."
            ])
            cv2.waitKey(3000)

            # Offer restart option after any match finish
            gui.display_frame(frame, text=result, details=[f"{result}", "Press 'r' to play again or 'q' to quit."])
            print(f"Match finished: {result}. Waiting for user to press 'r' to restart or 'q' to quit.")
            key = gui.wait_for_key(0)
            if toss_manager:
                toss_manager.release_camera()
            if gameplay_manager:
                gameplay_manager.release_camera()
            if gui:
                gui.close()
            if key == ord('r'):
                print("Restarting match as requested.")
                continue
            else:
                print("Exiting as requested.")
                break

        except Exception:
            print("Exception occurred during game loop:")
            traceback.print_exc()
            try:
                if toss_manager:
                    toss_manager.release_camera()
            except Exception:
                pass
            try:
                if gameplay_manager:
                    gameplay_manager.release_camera()
            except Exception:
                pass
            try:
                if gui:
                    gui.close()
            except Exception:
                pass
            break


if __name__ == "__main__":
    main()

