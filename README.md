# inky-impression-pim600

Display network information on a Pimoroni Inky Impression 4" e-ink display (PIM600) connected to a Raspberry Pi.

https://shop.pimoroni.com/products/inky-impression-4

## Usage

```bash
python3 impression_netid.py --message "192.168.1.50" --colour blue
```

Options:
- `--message` / `-m`: IP address or message to display (required)
- `--colour` / `-c`: Text color - black, red, yellow, blue, green (default: black)

## Example

```bash
python3 impression_netid.py -m "192.168.1.50" -c "blue"
```

Displays:
- Hostname at top
- IP address in center
- MAC address at bottom

## Requirements

- Inky Impression 4" (PIM600) connected to Raspberry Pi
- Python 3
- `inky` library: `pip3 install inky[rpi]`
- `pillow` (PIL)
