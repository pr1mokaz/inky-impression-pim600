#!/usr/bin/env python3
"""Wind speed dashboard for Inky Impression 4" display."""

import argparse
from PIL import Image, ImageFont, ImageDraw
from inky import Inky7Colour
import gpiodevice

# Monkey-patch gpiodevice to handle None pins gracefully
original_check = gpiodevice.check_pins_available

def patched_check_pins_available(chip, pins):
    if pins is None:
        return True
    filtered_pins = {k: v for k, v in pins.items() if v is not None}
    if not filtered_pins:
        return True
    return original_check(chip, filtered_pins)

gpiodevice.check_pins_available = patched_check_pins_available

from wind_data import get_wind_data

print("Wind Speed Dashboard")

parser = argparse.ArgumentParser()
parser.add_argument("--colour", "-c", type=str, default="blue", choices=["black", "red", "yellow", "blue", "green", "white", "orange"])
args = parser.parse_args()

# Initialize display
inky_display = Inky7Colour(h_flip=True, v_flip=True)
print(f"Display native: {inky_display.resolution}")

# Get wind data
wind = get_wind_data()

# Create image in TRUE PORTRAIT mode (400 wide x 640 tall)
portrait_width = 400
portrait_height = 640

img = Image.new("P", (portrait_width, portrait_height))
draw = ImageDraw.Draw(img)

# Background: white
draw.rectangle((0, 0, portrait_width, portrait_height), fill=inky_display.WHITE)

print(f"Drawing in portrait: {portrait_width}x{portrait_height}")

# Working dimensions for portrait layout
w, h = portrait_width, portrait_height

# Load fonts
try:
    banner_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 72)
    large_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 56)
    small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except:
    banner_font = ImageFont.load_default()
    title_font = ImageFont.load_default()
    large_font = ImageFont.load_default()
    small_font = ImageFont.load_default()

# Color scheme
colour_map = {
    "black": inky_display.BLACK,
    "red": inky_display.RED,
    "yellow": inky_display.YELLOW,
    "blue": inky_display.BLUE,
    "green": inky_display.GREEN,
    "white": inky_display.WHITE,
    "orange": inky_display.ORANGE,
}
primary_color = colour_map.get(args.colour, inky_display.BLUE)

# Top banner
banner_height = 50
draw.rectangle((0, 0, w, banner_height), fill=inky_display.BLACK, width=0)
banner_text = "Wind Sensor #1"
banner_bbox = draw.textbbox((0, 0), banner_text, font=banner_font)
banner_x = (w - (banner_bbox[2] - banner_bbox[0])) // 2
banner_y = (banner_height - (banner_bbox[3] - banner_bbox[1])) // 2
draw.text((banner_x, banner_y), banner_text, fill=inky_display.WHITE, font=banner_font)

def draw_box(x, y, width, height, value, label, bg_color, text_color):
    """Draw a box with value and label (solid fill)."""
    # Draw box with solid fill
    draw.rectangle((x, y, x + width, y + height), fill=bg_color, width=0)
    
    # Draw value (large font, centered horizontally and vertically)
    value_bbox = draw.textbbox((0, 0), value, font=large_font)
    value_width = value_bbox[2] - value_bbox[0]
    value_height = value_bbox[3] - value_bbox[1]
    value_x = x + (width - value_width) // 2
    value_y = y + (height - value_height - 40) // 2  # Leave room for label below
    draw.text((value_x, value_y), value, fill=inky_display.WHITE, font=large_font)
    
    # Draw label (small font, centered horizontally, at bottom)
    label_bbox = draw.textbbox((0, 0), label, font=small_font)
    label_width = label_bbox[2] - label_bbox[0]
    label_x = x + (width - label_width) // 2
    label_y = y + height - 40
    draw.text((label_x, label_y), label, fill=inky_display.WHITE, font=small_font)

# Top: Current speed (large box, full width) - BLUE
box_start_y = banner_height + 10
current_height = 220
current_text = f"{wind.current_speed:.0f}"
draw_box(10, box_start_y, w - 20, current_height, current_text, "mph", inky_display.BLUE, inky_display.WHITE)

# Bottom: 2x2 grid for max speeds
grid_start_y = box_start_y + current_height + 10
grid_width = w - 20
grid_height = h - grid_start_y - 10

# Calculate box dimensions for 2x2 grid
box_width = (grid_width - 5) // 2  # 5 pixels gap between columns
box_height = (grid_height - 5) // 2  # 5 pixels gap between rows
gap = 5

# Box 1: Daily Max (top-left, BLACK)
draw_box(10, grid_start_y, box_width, box_height, f"{wind.max_1d:.0f}", 
         f"Daily\n{wind.max_1d_time}", inky_display.BLACK, inky_display.WHITE)

# Box 2: Weekly Max (top-right, GREEN)
draw_box(10 + box_width + gap, grid_start_y, box_width, box_height, f"{wind.max_1w:.0f}", 
         f"Weekly\n{wind.max_1w_datetime}", inky_display.GREEN, inky_display.WHITE)

# Box 3: Monthly Max (bottom-left, ORANGE)
draw_box(10, grid_start_y + box_height + gap, box_width, box_height, f"{wind.max_1m:.0f}", 
         f"Monthly\n{wind.max_1m_datetime}", inky_display.ORANGE, inky_display.WHITE)

# Box 4: All Time Max (bottom-right, RED)
draw_box(10 + box_width + gap, grid_start_y + box_height + gap, box_width, box_height, 
         f"{wind.max_alltime:.0f}", f"All-Time\n{wind.max_alltime_datetime}", inky_display.RED, inky_display.WHITE)

# Update display
# Rotate 90 degrees to convert portrait (400x640) to landscape
# Resize to display resolution (640x400)
# Display's h_flip and v_flip handle the 180 degree orientation
img_rotated = img.rotate(90, expand=True)
img_rotated = img_rotated.resize((640, 400), Image.Resampling.LANCZOS)
inky_display.set_image(img_rotated)
inky_display.show()

print(f"Current: {wind.current_speed} mph")
print(f"Max 1d: {wind.max_1d} mph at {wind.max_1d_time}")
print(f"Max 1w: {wind.max_1w} mph at {wind.max_1w_datetime}")
print(f"Max 1m: {wind.max_1m} mph at {wind.max_1m_datetime}")
print(f"Max all time: {wind.max_alltime} mph on {wind.max_alltime_datetime}")
print("Dashboard updated!")

