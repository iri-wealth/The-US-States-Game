"""
This program is based on the quiz game "The States of the World". link: https://www.sporcle.com/games/g/states.
"""
import turtle
import csv
import time

# --- Data and Core Component Classes ---

class State:
    """Represents a single state with its name and coordinates. These data is loaded from a CSV file."""
    def __init__(self, name, x, y):
        self.name = name
        self.x = int(x)
        self.y = int(y)

class Scoreboard(turtle.Turtle):
    """A turtle to display the player's score.
    The maximum score is determined by the number of states in the game."""
    def __init__(self, total_states): # class constructor
        super().__init__() # inherits from Turtle class
        self.hideturtle()
        self.penup()
        self.color("black")
        self.goto(350, 270) # Location on the turtle screen where the scoreboard will be displayed
        self.total_states = total_states

    def update(self, score):
        self.clear()
        self.write(f"Score: {score}/{self.total_states}", align="right", font=("Arial", 12, "bold"))

class Timer(turtle.Turtle):
    """A turtle to display the countdown timer."""
    def __init__(self, initial_time=300): # 5 minutes for better playability
        super().__init__()
        self.hideturtle()
        self.penup()
        self.color("black")
        self.goto(-350, 270) # Defines location of the turtle screen where the timer will be displayed
        self.initial_time = initial_time
        self.time_left = self.initial_time

    def update(self):
        self.clear()
        minutes, seconds = divmod(self.time_left, 60) # a tuple unpacking (integer-min, float-seconds)
        # representing the quotient and remainder of dividing the time_left by 60 - how many minutes and sec left.
        self.write(f"Time: {minutes:02d}:{seconds:02d}", align="left", font=("Arial", 12, "bold"))

    def reset(self):
        self.time_left = self.initial_time
        self.update()

    def subtract_time(self, seconds):
        """Subtracts seconds from the timer and returns True if time is still left."""
        if self.time_left > 0:
            self.time_left -= seconds
            if self.time_left < 0:
                self.time_left = 0
            self.update()
        return self.time_left > 0

class Player:
    """Represents the player's score."""
    def __init__(self):
        self.correct_guesses = 0

# --- Main Game Logic Class ---

class StatesGame:
    """Manages the overall game state and logic."""
    def __init__(self):
        # Screen and Turtle Setup
        self.screen = turtle.Screen()
        self.setup_screen()

        # Game State
        self.all_states = {}
        self.states_to_guess = {}
        self.load_states()

        # Game Components
        self.player = Player()
        self.scoreboard = Scoreboard(len(self.all_states))
        self.timer = Timer()

        # On-screen Writers
        self.state_writer = turtle.Turtle(visible=False)
        self.message_writer = turtle.Turtle(visible=False)
        self.setup_writers()

    def setup_screen(self):
        self.screen.title("The U.S. States Guessing Game")
        self.screen.bgpic("blank_states_img.gif")
        self.screen.setup(width=800, height=600)
        self.screen.tracer(0) # Turn off automatic screen updates

    def setup_writers(self):
        # State Writer
        self.state_writer.penup()
        self.state_writer.color("red") # defines the text color and position of the state name on the map.

        # Message Writer (for all messages)
        self.message_writer.penup()
        self.message_writer.color("green") # this is the color of all the messages
        # that appear on the top of the screen.
        self.message_writer.goto(0, 260)  # Position at the top of the screen

    def display_message(self, message):
        """Displays a message at the top of the screen."""
        self.message_writer.clear()
        self.message_writer.write(message, align="center", font=("Arial", 16, "bold"))
        self.screen.update()

    def load_states(self):
        with open("50_states.csv", "r") as file:
            csv_reader = csv.reader(file)
            next(csv_reader)  # Skip header, because the header is string and not needed as data.
            for name, x, y in csv_reader:
                self.all_states[name] = State(name, x, y)
        self.states_to_guess = self.all_states.copy()
        """ I create a shallow copy of the dictionary. Because we don't want to modify the original dictionary
         when a player continues guessing. Otherwise we will lose data
        from the original dictionary."""

    def end_game(self, message):
        """Displays the final message at the top of the screen."""
        self.display_message(message)

    def run(self):
        """Starts and manages the main game loop."""
        while True:  # Main game loop
            self.reset_game()
            self.timer.reset()
            self.scoreboard.update(self.player.correct_guesses)
            self.screen.update()

            while len(self.states_to_guess) > 0 and self.timer.time_left > 0:
                start_time = time.time()

                guess = self.screen.textinput(
                    title=f"{self.player.correct_guesses}/{len(self.all_states)} States Correct",
                    prompt="Enter a state's name:"
                )

                end_time = time.time()

                # Subtract the time the player took to guess.
                elapsed_seconds = round(end_time - start_time)
                self.timer.subtract_time(elapsed_seconds)

                if guess is None: # User clicked "Cancel" on the popup
                    self.end_game("Game quit. See you next time!")
                    break

                guess_title_case = guess.title()
                if guess_title_case in self.states_to_guess:
                    state = self.states_to_guess.pop(guess_title_case)
                    self.state_writer.goto(state.x, state.y)
                    self.state_writer.write(state.name, align="center", font=("Arial", 8, "bold"))
                    self.player.correct_guesses += 1
                    self.scoreboard.update(self.player.correct_guesses)
                    self.display_message(f"Correct! You found {state.name}!")
                else:
                    self.display_message("Incorrect, Try again!")

                self.screen.update()

            # After the inner loop, determine and display the final outcome
            if not self.states_to_guess:
                self.end_game("Congratulations, you've guessed all the states!")
            elif self.timer.time_left <= 0:
                self.end_game("Time's up! Game Over!")

            # Ask if the player wants to play again
            play_again = self.screen.textinput("Play Again", "Do you want to play again? (yes/no): ")
            if play_again.lower() != 'yes':
                self.display_message("Thank you for playing. Goodbye!")
                self.screen.update()
                time.sleep(3)  # Give time for the message to be read
                break

        self.screen.bye()  # Close the game window

    def reset_game(self):
        """Resets the game state for a new round."""
        self.states_to_guess = self.all_states.copy()
        self.player.correct_guesses = 0
        self.state_writer.clear()
        self.message_writer.clear()
        self.timer.reset()
        self.scoreboard.update(0)
        self.screen.update()

if __name__ == "__main__":
    # Ensure you have 'blank_states_img.gif' and '50_states.csv' in the same folder
    game = StatesGame()
    game.run()


