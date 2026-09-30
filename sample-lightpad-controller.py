from gpiozero import PWMLED
from signal import pause
import sys
# change these values to use whatever GPIO pins are available
# enter the command "pinout" in terminal to list all GPIO
"""
Note from Addy (Sept 2026):
PWM pins have accurate duty cycles, other GPIO do not!!
Upon testing GPIO15 for PWM mode the pulse is inaccurate
example: expected 2ms pulse in 10ms period, got 4.875ms pulse in 10ms period
reference: pinout.xyz/pinout/pwm
"""
LED_visible_660_pin = 13
LED_infrared_850_pin = 18

ledA = PWMLED(LED_visible_660_pin)
ledB = PWMLED(LED_infrared_850_pin)
#these PWMLED can output a specific brightness with the PWMLED.value attribute (range 0.0-1.0 aka 0-100%)

ledArr = [ledA, ledB] #used in quit_prog

# default brightness values
statA = 0.0
statB = 0.0

help_string = """
OPTIONS
-h, --help						prints command options
-s, --status						prints values of all LEDs
-q, --quit						sets all LEDs back to 0% and quits program
-o, --off						sets all LEDs back to 0%
-b, --brightness CHAR VALUE				sets LED 'CHAR' to 'VALUE', and sets all other LEDs to 0.0
-d, --demo						pulses all LEDs in a loop
"""
next_input = "Enter command here: "


#untested, for demonstration purposes
def demo(statA = -1.0, statB = -1.0):
	ledA.pulse()
	pause()
	ledB.pulse()
	pause()

def print_next_input():
	_input_args()

def help():
	print(help_string)

def status():
	print("STATUS: LED 'A'-", ledA.value*100, "% BRIGHTNESS")
	print("STATUS: LED 'B'-", ledB.value*100, "% BRIGHTNESS")

def quit_prog():
	for each in ledArr:
		each.value = 0.0
	print("LEDs off")
	sys.exit("Exit successful")

def brightness(target = 'C', value = 0.0):
	if 		target == 'A':
		print("Now setting LED 'A' to ", value*100, "% brightness")
		ledArr[0].value = value
		ledArr[1].value = 0.0 #comment out of you want the ability to set both LEDs ON at once
	elif 	target == 'B':
		print("Now setting LED 'B' to ", value*100, "% brightness")
		ledArr[1].value = value
		ledArr[0].value = 0.0
		
	elif 	target == 'C':
		print("Invalid arguments")
		help()
	else:
		help()

def off():
	#print("Turning OFF LED 'A'...")
	brightness(target = 'A', value = 0.0)
	#print("Turning OFF LED 'B'...")
	brightness(target = 'B', value = 0.0)
	print("All LEDs powered off successfully")
	status()
	

def startup():
	#startup text
	print("____Sample LED Lightstrip Controller____")
	# check if something is connected to the pins TODO loading bar? add error checks here
	print("INFO: LED 'A' connects to GPIO ", LED_visible_660_pin, " (LED_visible_660_pin)\nINFO: LED 'B' connects to GPIO ", LED_infrared_850_pin, " (LED_infrared_850_pin)")
	status()
	help()
	print_next_input()

def _input_args():
	inp = input(next_input)
	args = inp.split()
	if 		args[0] == '-h' or args[0] == '--help':
		help()
	elif 	args[0] == '-s' or args[0] == '--status':
		status()
	elif 	args[0] == '-q' or args[0] == '--quit':
		quit_prog()
	elif 	args[0] == '-o' or args[0] == '--off':
		off()
	elif 	args[0] == '-b' or args[0] == '--brightness':
		if float(args[2]) <= 1.0:
			brightness(target= args[1], value= float(args[2]))
		else:
			raise ValueError("Enter VALUE between 0.0 and 1.0")
	elif 	args[0] == '-d' or args[0] == '--demo':
		print("Not supported yet")
	else:
		print("Input error")
		help()
	print_next_input()

startup()
#
#
#
