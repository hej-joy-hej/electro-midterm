import serial
import asyncio
import websockets
import time

# Configuration
SERIAL_PORT = '/dev/cu.usbmodem1101'  # Update this to your Arduino port
BAUD_RATE = 9600

# Store connected WebSocket clients
clients = set()

def find_arduino_port():
    """Helper function to find Arduino port on macOS"""
    import glob
    ports = glob.glob('/dev/cu.usbmodem*') + glob.glob('/dev/cu.usbserial*')
    if ports:
        return ports[0]
    return None

async def handle_client(websocket):
    """Handle new WebSocket connections"""
    clients.add(websocket)
    print(f"Client connected. Total clients: {len(clients)}")
    try:
        await websocket.wait_closed()
    finally:
        clients.remove(websocket)
        print(f"Client disconnected. Total clients: {len(clients)}")

async def broadcast(message):
    """Send message to all connected clients"""
    if clients:
        await asyncio.gather(
            *[client.send(message) for client in clients],
            return_exceptions=True
        )

async def read_serial():
    """Read from Arduino and broadcast to WebSocket clients"""
    # Try to auto-detect Arduino port
    port = find_arduino_port()
    if port:
        print(f"Found Arduino on: {port}")
        serial_port = port
    else:
        serial_port = SERIAL_PORT
        print(f"Using configured port: {serial_port}")
    
    try:
        # Connect to Arduino
        ser = serial.Serial(serial_port, BAUD_RATE, timeout=1)
        time.sleep(2)  # Wait for Arduino to initialize
        print("Connected to Arduino")
        
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8').strip()
                print(f"Received: {line}")
                
                # Only broadcast MOTION and NO_MOTION messages
                if line == "MOTION":
                    await broadcast("MOTION")
                elif line == "NO_MOTION":
                    await broadcast("NO_MOTION")
            
            await asyncio.sleep(0.05)  # Small delay
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'ser' in locals():
            ser.close()

async def main():
    """Main function to run WebSocket server and serial reader"""
    print("Starting WebSocket server on ws://localhost:8765")
    print("Open display.html in your browser")
    
    # Start WebSocket server
    server = await websockets.serve(handle_client, "localhost", 8765)
    
    # Start serial reader
    serial_task = asyncio.create_task(read_serial())
    
    # Keep running
    await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(main())
