# Quectel AT Commands Script

A Python script for controlling Quectel modems using AT commands.

## Requirements

```bash
pip install quectelatcommands
```

## Usage

1. Update the COM port in `script.py`:
   ```python
   modem_port = "COM9"  # Change to your actual COM port
   ```

2. Run the script:
   ```bash
   python script.py
   ```

## Functions

- `initialize_modem()` - Connect to Quectel modem with retry logic
- `get_modem_info()` - Retrieve modem identification
- `disable_radio()` - Run AT+CFUN=0 command
- `enable_radio()` - Run AT+CFUN=1 command
- `close_modem()` - Safely close connection
- `kill_port_processes()` - Clean up hanging processes


## Hardware

Tested with Quectel RMU500-EV 5G module.
