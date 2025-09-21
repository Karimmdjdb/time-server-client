from sys import argv, exit, maxsize
from signal import signal, SIGINT
from socket import socket, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR
from mytime import get_timestamp_ms
from struct import unpack

server_ip, server_port = "127.0.0.1", 10002
soc:socket = None

def safe_exit(signal, frame) :
    soc.close()
    exit(0)

signal(SIGINT, safe_exit)

def main(args) :
    global soc

    limit = int(args[0]) if len(args) == 1 else 10

    rtts = []
    max_rtt = -maxsize-1
    min_rtt = maxsize

    print(f"BENCHMARK {server_ip}'s clock difference.")
    # evaluate RTT 10 times
    for i in range(limit) :
        # create TCP socket
        soc = socket(AF_INET, SOCK_STREAM)

        # allows address fast reuse
        soc.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

        # connect to server
        soc.connect((server_ip, server_port))

        # send request
        t1 = get_timestamp_ms()
        soc.send("test".encode('utf-8'))

        # wait answer
        server_timestamp = unpack('!Q', soc.recv(2048))
        t2 = get_timestamp_ms()

        # calculate RTT
        rtt = t2-t1
        print(f"paquet recieved from {server_ip}: RTT={rtt:.3f} ms")
        rtts.append(rtt)
        max_rtt = max(max_rtt, rtt)
        min_rtt = min(min_rtt, rtt)
        soc.close()

    # estimate the clock difference and average RTT
    avg_rtt = sum(rtts)/len(rtts)
    diff = avg_rtt/2

    # show stats
    print(f"\n--- benchmark statistics ---")
    print(f"RTT min/avg/max = {min_rtt:.3f}/{avg_rtt:.3f}/{max_rtt:.3f} ms")
    print(f"clock difference estimation= {diff:.3f} ms")
if __name__ == "__main__" :
    main(argv[1:])