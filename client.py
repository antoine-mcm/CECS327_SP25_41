###############################
# Antoine Merino, Khanh Hoang #
#   CECS 327 - Assignment 8   #
#          client.py          #
###############################

import socket
import ipaddress

def getServerAddress() -> tuple[str, int]: # Sets IP
    isConfirmed = False
    serverAddress = ''
    port = 0
    while not isConfirmed:
        try:
            serverAddress = input("Please type the server's IP: ")
            if serverAddress != 'localhost': # so that localhost may be used for testing purposes.
                addressAsIP = ipaddress.ip_address(serverAddress) # if this raises an error, the IP is invalid
            port = int(input("Please type the server's port: "))
            confirm = input(f"Is this correct?\nServer IP: {serverAddress}\nPort: {port}\nY/N: ").upper()

            if confirm not in ('Y', 'N'):
                raise ValueError()
            isConfirmed = 'Y' == confirm 

        except:
            print("\nInvalid input. Please try again.")
    return (serverAddress, port)


def main():
    Socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    hostPort = getServerAddress()
    serverAddress = hostPort[0]
    port = hostPort [1]

    print(f"\nProvided:\n- Server IP: {serverAddress}\n- Port: {port}")

    myServer = 'X' 
    # Check if it's my own server
    while myServer.upper() not in ('Y','N'):
        myServer = input(f"Is the destination server created by the same person who made this client?\nY/N: ").upper()
    
    isMyServer = myServer.upper() == 'Y'
        
    Socket.connect(hostPort) # Connect to server

    if isMyServer:
        Socket.send(bytearray(str('[A client has connected.]'), encoding='utf-8')) 
    # announce to server (especially if it's the server I have made), that it has connected.

    while True:
        print("\nPlease enter a message.\n- Type 'exit' to disconnect")
        if isMyServer:
            print("- Type 'terminate' to shut down the server.)")

        message = input(">")
        
        if message.lower() == 'terminate' and isMyServer:
            Socket.send(bytearray(str('terminate030119490'), encoding='utf-8'))
            print('[Disconnecting and shutting down server...]')
            break

        if message.lower() == 'exit()':
            message = 'exit'

        Socket.send(bytearray(str(message), encoding='utf-8'))
        if message.lower() == 'exit':
            print('[Disconnecting...]')
            break
        
        serverResponse = Socket.recv(2048).decode('utf-8')
        print(f'\n[Server reply received!]\n{serverResponse}')

    Socket.close()

if __name__ == '__main__':
    main()

