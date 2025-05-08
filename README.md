**Antoine Merino, Khanh Hoang**

**CECS 327 Intro to Networking and Distributed Systems Sec 01**
# Assignment 8: Build an End-to-End IoT System
## Prerequisites
- Python 3.11+
- Python Modules
  - sqlalchemy
  - pytz
  - psycopg2
  - configparser
  - numpy
  - json
  - ipaddress
  - socket
  - time
  - datetime

## Instructions
These instructions assume the reader knows how to run python code.
Otherwise, the reader may run Python code using the command line within the directory of the python files as follows:
`python server.py` or `python client.py`
### Instructions for server.py
1. Download the contents of the repository as a zip file.
2. Extract the zip to the folder you wish to run the server from.
3. Either create a dbConfig.ini in the same directory as your server, or run the server.py to generate one.
4. Add a postgresql connection url to the config.
   - NOTE: Keys will likely not match other people's databases, and will, as such, require modification 
5. The server will prompt you regarding IP address and port.
   - The steps will be self-explanatory, but it will ask you to verify if you want to use the specified IP address
   - Then, it will check if the port you enter is valid.
6. The server, once running, can be left alone.

### Instructions for client.py
1. Download the contents of the repository as a zip file.
2. Extract the zip to the folder you wish to run the client from.
3. The server will prompt you regarding IP address and port.
   - The steps will be self-explanatory, but it will ask you to verify if you want to use the specified IP address
   - Then, it will ask you if the port you enter is what you want.
   - If the connection succeeds (i.e. the server exists at specified IP and port), there will be no issues.
4. The user will be prompted whether the server is the same as from this repository
   1. User may respond (y/n)
5. The user, if connected, will then be presented valid queries which are selected by number.
   1. Valid Queries:
      1. What is the average moisture inside my kitchen fridge in the past three hours?
      2. What is the average water consumption per cycle in my smart dishwasher?
      3. Which device consumed more electricity among my three IoT devices (two refrigerators and a dishwasher)?
      4. Exit (exits client)
   2. If the user responded Y to whether the server is authored by us, then additional options "terminate" and "refresh" will be presented.
      1. Terminate (kills the server and exits client)
      2. Refresh (refresh the cache by reconstructing DBCache object)
   
