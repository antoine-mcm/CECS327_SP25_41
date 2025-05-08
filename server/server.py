###############################
# Antoine Merino, Khanh Hoang #
#   CECS 327 - Assignment 8   #
#          server.py          #
###############################

import socket
import ipaddress
import datetime
import time
import os
from pytz import timezone, UTC
from dbCache import DBCache
# prerequisite: SQLAlchemy
# recommend: use virtual environment (venv) to separate from global modules
configPath = 'dbConfig.ini'
from configparser import ConfigParser
config = ConfigParser()
if not os.path.exists(configPath):
    with open(configPath, 'w') as configFile:
        configFile.write("[DATABASE]\n"+
                         "connectionString = postgresql://")
        
    print('No initial config file found. Config file created.\n' \
    'Please add a database connection string to the config before proceeding.')
    input()
    exit(-1)

def getHost() -> str: # Sets IP
    isConfirmed=False
    host = ''
    while not isConfirmed: # Verify address for use
        try:
            host = input("Please type this device's IP: ")
            if host != 'localhost': # so that localhost may be used for testing purposes.
                hostAsIP = ipaddress.ip_address(host) # if this raises an error, the IP is invalid
            confirm = input(f"Is this correct?\nServer IP: {host}\nY/N: ").upper()
            if confirm not in ('Y', 'N'):
                raise ValueError()
            isConfirmed = 'Y' == confirm 
        except:
            print("Invalid input. Please try again.\n")
    return host

def getHostPort() -> tuple[str, int]:
    host = getHost() 
    port = 0
    # Check if port is valid.
    isOpenPort = False
    while not isOpenPort or port == 0:
        try: # Try to see if port will be bound successfully.
            isOpenPort = True
            Socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            port = int(input("Please provide a port number (type 0 to change IP): "))
            if port == 0:
                host = getHost()
            Socket.bind((host, port))
        except socket.error as exception: # If there is an issue, the port will be closed.
            print(exception)
            isOpenPort = False
            print('Either port number is in use, or input is invalid. Please choose a different port.')
        
        finally: # Close socket, regardless of whether socket if valid or not, for safety.
            Socket.close()
            
    if isOpenPort and port != 0:
        return (host, port) # return host and port as tuple
    
def convert_pst(time):
    pst = timezone('US/Pacific')
    return time.replace(tzinfo=UTC).astimezone(pst)

def convert_liters_to_gallon(liters):
    return liters*0.264172

def convert_moisture(value):
    return round(min(max((value / 1023)*100,0),100),2)

db_cache = DBCache()

def updateCache():
    """
    This function updates the DBCache.
    """
    print("Updating cache...")
    global db_cache 
    db_cache = DBCache()  # Reconstruct the cache
    now = datetime.datetime.now()
    update_timestamp = f"Cache updated at: {now.strftime('%Y-%m-%d %H:%M:%S')}"
    print(update_timestamp)
    return (db_cache, update_timestamp)

def main():
    hostPort = getHostPort() # grab host port pair
    # grabbing port from the resulting host port tuple
    port = hostPort[1]

    print() # new line

    print(f'\nInitializing socket on port {port}.\n')
    Socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    Socket.bind(hostPort)
    Socket.listen(5)
    print(f'Socket is now listening on port {port}.\n')

    data = ''
    while data != 'terminate-25PCxYTtkY':
        inSocket, inAddress = Socket.accept()
        start_time = time.time()
        while True:
            cur_time = time.time()
            if (cur_time - start_time) >= (30 * 60):
                updateCache()
                start_time = cur_time

            data = inSocket.recv(2048).decode('utf-8')
            # catch keywords used to indicate closure of client or shut down of server
            if data.lower() == 'terminate-25PCxYTtkY': 
                print('[Terminating server...]\n')
                break
            elif data.lower() == 'exit':
                print('[A client has disconnected.]\n') 
                break
            elif data == '[A client has connected.]':
                print(data+'\n')
            # regular operation - receive message and reply with capitalized (full uppercase) version of client's message
            elif len(data)>= 1:
                print(f'[Client message received!]\n{data}\n')
                response = "Unrecognized query."
                # Moisture query
                if "moisture" in data.lower() and "fridge" in data.lower():
                    response = db_cache.cachedResponses[0]
                # Water consumption query
                elif "water consumption" in data.lower() and "dishwasher" in data.lower():
                    response = db_cache.cachedResponses[1]
                # Electricity usage query
                elif "electricity" in data.lower():
                    response = db_cache.cachedResponses[2]
                elif "refresh" in data.lower() or \
                    "update" in data.lower():
                    print("Server will begin to refresh/update cache.")
                    response = updateCache()[1]
                print(f'[Server is sending a reply...]\n') 
                inSocket.send(bytearray(str(response), encoding='utf-8'))  
            else:
                validQueries = 'The query received by the server is invalid.\n\n' \
                    'Valid Queries:\n' \
                    '1. What is the average moisture inside my kitchen fridge in the past three hours?\n' \
                    '2. What is the average water consumption per cycle in my smart dishwasher?\n' \
                    '3. Which device consumed more electricity among my three IoT devices (two refrigerators and a dishwasher)?\n'
                inSocket.send(bytearray(str(validQueries), encoding='utf-8'))
    Socket.close()
#db_cache = None
if __name__ == '__main__':
    main()
