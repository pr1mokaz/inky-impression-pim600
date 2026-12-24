#!/usr/bin/env python3
import argparse
import socket
import subprocess
from PIL import Image, ImageFont, ImageDraw

# Monkey-patch gpiodevice to handle None pins gracefully
import gpiodevice
original_check = gpiodevice.check_pins_available

def patched_check_pins_available(chip, pins):
    # Handle None pins argument
    if pins is None:
        return True
    # Filter out None pins before checking
    filtered_pins = {k: v for k, v in pins.items() if v is not None}
    if not filtered_pins:
        return True
    return original_check(chip, filtered_pins)

gpiodevice.check_pins_available = patched_check_pins_available

from inky import Inky7Colour

print("Inky Impression 4\" (PIM600): Network ID Display")

parser = argparse.ArgumentParser()
parser.add_argument("--message", "-m", type=str, help="message to display")
parser.add_argument("--colour", "-c", type=str, default="black", choices=["black", "red", "yellow", "blue", "green"])
args = parser.parse_args()

inky_display = Inky7Colour(h_flip=True, v_flip=True)

print(f"Display: {inky_display.resolution} (rotated 180°)")

# Create a new image
img = Image.new("P", inky_display.resolution)
draw = ImageDraw.Draw(img)

# Fill background with yellow
draw.rectangle((0, 0, inky_display.resolution[0], inky_display.resolution[1]), fill=inky_display.YELLOW)

# Add a colored stripe at top (blue)
stripe_height = 60
draw.rectangle((0, 0, inky_display.resolution[0], stripe_height), fill=inky_display.BLUE)

# Get hostname
hostname = socket.gethostname()

# Get IP address (try to get the actual network IP)
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip_address = s.getsockname()[0]
    s.close()
except:
    ip_address = "unknown"

# Use provided message or default to IP
message = args.message if args.message else ip_address

# Try to get MAC address
try:
    mac_output = subprocess.check_output(['cat', '/sys/class/net/eth0/address'], text=True).strip()
except:
    try:
        mac_output = subprocess.check_output(['cat', '/sys/class/net/wlan0/address'], text=True).strip()
    except:
        mac_output = "unknown"

# Font sizes (adjust for Inky Impression 4")
title_size = 36
info_size = 48
small_size = 24

try:
    title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", title_size)
    info_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", info_size)
    small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", small_size)
except:
    title_font = ImageFont.load_default()
    info_font = ImageFont.load_default()
    small_font = ImageFont.load_default()

# Map colour names to inky palette indices
colour_map = {
    "black": inky_display.BLACK,
    "red": inky_display.RED,
    "yellow": inky_display.YELLOW,
    "blue": inky_display.BLUE,
    "green": inky_display.GREEN,
    "white": inky_display.WHITE,
    "orange": inky_display.ORANGE,
}
text_colour = colour_map.get(args.colour, inky_display.BLACK)

# Draw hostname at top (white text on blue stripe)
y_pos = 15
hostname_bbox = draw.textbbox((0, 0), hostname, font=title_font)
hostname_width = hostname_bbox[2] - hostname_bbox[0]
hostname_x = (inky_display.resolution[0] - hostname_width) // 2
draw.text((hostname_x, y_pos), hostname, fill=inky_display.WHITE, font=title_font)

# Draw IP address in center (red text on yellow background)
y_pos = (inky_display.resolution[1] // 2) - 30
message_bbox = draw.textbbox((0, 0), message, font=info_font)
message_width = message_bbox[2] - message_bbox[0]
message_x = (inky_display.resolution[0] - message_width) // 2
draw.text((message_x, y_pos), message, fill=inky_display.RED, font=info_font)

# Draw MAC address at bottom (green text on yellow background)
y_pos = inky_display.resolution[1] - 50
mac_bbox = draw.textbbox((0, 0), mac_output, font=small_font)
mac_width = mac_bbox[2] - mac_bbox[0]
mac_x = (inky_display.resolution[0] - mac_width) // 2
draw.text((mac_x, y_pos), mac_output, fill=inky_display.GREEN, font=small_font)

# Update the display
inky_display.set_image(img)
inky_display.show()

print(f"Hostname: {hostname}")
print(f"Message: {message}")
print(f"MAC: {mac_output}")
print("Display updated successfully!")
