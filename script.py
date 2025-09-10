#!/usr/bin/env python3
"""
Simple Quectel AT+CFUN Script
Connects to Quectel modem and runs AT+CFUN=0 (disable) and AT+CFUN=1 (enable)
"""

import time
import logging
import serial
import serial.tools.list_ports
from quectelatcommands import QuectelModemATCommands

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_port_availability(port):
    """
    Check if a COM port is available
    
    Args:
        port (str): COM port to check
        
    Returns:
        bool: True if port exists and is available, False otherwise
    """
    try:
        # List all available ports
        available_ports = [p.device for p in serial.tools.list_ports.comports()]
        
        if port not in available_ports:
            logger.error(f"Port {port} not found. Available ports: {available_ports}")
            return False
        
        # Try to open the port briefly to check availability
        test_serial = serial.Serial()
        test_serial.port = port
        test_serial.baudrate = 115200
        test_serial.timeout = 1
        test_serial.open()
        test_serial.close()
        logger.info(f"Port {port} is available")
        return True
        
    except serial.SerialException as e:
        if "in use" in str(e).lower() or "access is denied" in str(e).lower():
            logger.warning(f"Port {port} is currently in use")
            return False
        else:
            logger.error(f"Error checking port {port}: {e}")
            return False
    except Exception as e:
        logger.error(f"Unexpected error checking port {port}: {e}")
        return False

def force_close_port_connections(port):
    """
    Attempt to force close any existing connections on the port
    
    Args:
        port (str): COM port to force close
        
    Returns:
        bool: True if successful or port becomes available, False otherwise
    """
    try:
        logger.info(f"Attempting to force close connections on {port}...")
        
        # Try multiple approaches to close the port
        for attempt in range(3):
            try:
                # Method 1: Try to open and immediately close
                temp_serial = serial.Serial(port, 115200, timeout=0.1)
                temp_serial.close()
                logger.info(f"Successfully closed connection on {port}")
                time.sleep(0.5)
                return True
            except:
                pass
            
            # Method 2: Wait and retry
            time.sleep(1)
            if check_port_availability(port):
                return True
        
        logger.warning(f"Could not force close connections on {port}")
        return False
        
    except Exception as e:
        logger.error(f"Error force closing port {port}: {e}")
        return False

def initialize_modem(port, baudrate=115200, retry_attempts=3):
    """
    Initialize and open connection to Quectel modem with retry logic
    
    Args:
        port (str): COM port (e.g., "COM9")
        baudrate (int): Communication baudrate
        retry_attempts (int): Number of retry attempts if port is in use
        
    Returns:
        QuectelModemATCommands: Modem object if successful, None if failed
    """
    for attempt in range(retry_attempts):
        try:
            logger.info(f"Connecting to Quectel modem on {port} (attempt {attempt + 1}/{retry_attempts})...")
            
            # Check if port is available first
            if not check_port_availability(port):
                logger.warning(f"Port {port} not available, attempting to force close connections...")
                if not force_close_port_connections(port):
                    if attempt < retry_attempts - 1:
                        logger.info(f"Retrying in 2 seconds...")
                        time.sleep(2)
                        continue
                    else:
                        logger.error(f"Failed to make port {port} available after {retry_attempts} attempts")
                        return None
            
            # Try to initialize modem
            modem = QuectelModemATCommands(port, baudrate)
            modem.open()
            logger.info("Modem connection established successfully")
            return modem
            
        except Exception as e:
            error_msg = str(e).lower()
            if "in use" in error_msg or "access is denied" in error_msg:
                logger.warning(f"Port {port} is in use (attempt {attempt + 1}/{retry_attempts})")
                if attempt < retry_attempts - 1:
                    logger.info("Attempting to force close and retry...")
                    force_close_port_connections(port)
                    time.sleep(2)
                    continue
            else:
                logger.error(f"Failed to initialize modem: {e}")
                
            if attempt == retry_attempts - 1:
                logger.error(f"Failed to initialize modem after {retry_attempts} attempts")
                return None
    
    return None

def get_modem_info(modem):
    """
    Get modem identification information
    
    Args:
        modem: QuectelModemATCommands object
        
    Returns:
        bool: True if successful, False if failed
    """
    try:
        logger.info("Getting modem information...")
        status, response = modem.generalCommands201DisplayProductIdentificationInformation()
        if status:
            logger.info(f"Modem Info: {response}")
            return True
        else:
            logger.warning("Could not get modem info")
            return False
    except Exception as e:
        logger.error(f"Error getting modem info: {e}")
        return False

def disable_radio(modem):
    """
    Run AT+CFUN=0 command to disable radio
    
    Args:
        modem: QuectelModemATCommands object
        
    Returns:
        bool: True if successful, False if failed
    """
    try:
        logger.info("Running AT+CFUN=0 (disable radio)...")
        status, response = modem.sendCommand("AT+CFUN=0")
        if status:
            logger.info(f"AT+CFUN=0 successful: {response}")
            return True
        else:
            logger.error(f"AT+CFUN=0 failed: {response}")
            return False
    except Exception as e:
        logger.error(f"Error running AT+CFUN=0: {e}")
        return False

def enable_radio(modem):
    """
    Run AT+CFUN=1 command to enable radio
    
    Args:
        modem: QuectelModemATCommands object
        
    Returns:
        bool: True if successful, False if failed
    """
    try:
        logger.info("Running AT+CFUN=1 (enable radio)...")
        status, response = modem.sendCommand("AT+CFUN=1")
        if status:
            logger.info(f"AT+CFUN=1 successful: {response}")
            return True
        else:
            logger.error(f"AT+CFUN=1 failed: {response}")
            return False
    except Exception as e:
        logger.error(f"Error running AT+CFUN=1: {e}")
        return False

def close_modem(modem):
    """
    Safely close modem connection
    
    Args:
        modem: QuectelModemATCommands object
    """
    if modem:
        try:
            modem.close()
            logger.info("Modem connection closed")
        except Exception as e:
            logger.error(f"Error closing modem: {e}")

def main():
    """Main function to run CFUN commands"""
    # Configure your COM port here (adjust as needed)
    modem_port = "COM9"  # Change to your actual COM port
    baudrate = 115200
    modem = None
    
    try:
        # Initialize modem connection with retry logic
        modem = initialize_modem(modem_port, baudrate, retry_attempts=3)
        if not modem:
            logger.error("Failed to initialize modem, exiting")
            return
        
        # Get modem information
        get_modem_info(modem)
        
        # Disable radio
        if not disable_radio(modem):
            logger.error("Failed to disable radio, exiting")
            return
        
        # Wait a moment
        time.sleep(2)
        
        # Enable radio
        if not enable_radio(modem):
            logger.error("Failed to enable radio, exiting")
            return
        
        logger.info("CFUN commands completed successfully!")
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    
    finally:
        # Close connection
        close_modem(modem)

if __name__ == "__main__":
    main()