"""Step 1: does the Pi see the button?

Wiring: one leg of the button on physical pin 9 (GND), the other on physical pin 11 (GPIO 17).
gpiozero uses GPIO numbers, not physical pin numbers, so the code says 17.
"""
from gpiozero import Button
from signal import pause

# Button(17) turns on the Pi's internal pull-up resistor: the pin reads "not pressed" until
# the button connects it to GND. bounce_time ignores the tiny electrical flicker a button
# makes when pressed, so one press prints once instead of several times.
button = Button(17, bounce_time=0.05)

button.when_pressed = lambda: print("pressed")
button.when_released = lambda: print("released")

print("Waiting for button on GPIO 17 (pin 11). Press it. Ctrl+C to stop.")
pause()
