from sys import argv
from signal import signal, SIGINT
from socket import socket, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR
from struct import pack
from mytime import get_timestamp_ms

server_port = 10002

soc:socket = None
socs:list[socket] = []

def safe_exit(signal, frame) :
    soc.close()
    for s in socs :
        s.close()
        socs.remove(s)
    print("\nServer exited successfully.")
    exit(0)

signal(SIGINT, safe_exit)

def main(args) :
    global soc
    # create TCP socket
    soc = socket(AF_INET, SOCK_STREAM)
    # allows address fast reuse
    soc.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    # bind socket
    soc.bind(('', server_port))

    # listen on port
    soc.listen(1)

    print(f"server listening on port {server_port}")
    # server loop
    while True :
        # accept connection
        conn_soc, _ = soc.accept()
        socs.append(conn_soc)

        # recieve request
        _ = conn_soc.recv(2048)

        # send timestamp
        conn_soc.send(pack('!Q', get_timestamp_ms(True)))

        # close connection socket
        socs.remove(conn_soc)
        conn_soc.close()


if __name__ == "__main__" :
    main(argv[1:])