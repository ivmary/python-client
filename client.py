import socket
import threading
import select
import os

def sender(sock, stop_event):
    try:
        while not stop_event.is_set():
            ready,_,_=select.select([0],[],[],0.5)
            if ready:
                    msg = input()
                    if not stop_event.is_set(): 
                            sock.sendall((msg+'\n').encode())
    except EOFError:
        pass
    finally:
        stop_event.set()

def parse_messages(buffer: bytearray, data: bytes) -> list[str]:
    buffer.extend(data)
    messages = []
    breakline = buffer.find(b'\n')

    while breakline != -1:
        messages.append(buffer[0:breakline].decode())
        del buffer[0:breakline+1]
        breakline = buffer.find(b'\n')

    return messages

def receiver(sock,stop_event):
    try:
        buffer = bytearray()
        while not stop_event.is_set():
            data = sock.recv(1024)
            if not data:
                break
            messages = parse_messages(buffer,data)
            for msg in messages: print(msg)
    finally:
        stop_event.set()

def main():
    HOST = os.getenv("SERVER_IP","localhost")
    PORT = int(os.getenv("SERVER_PORT",8080))

    threads = []
    stop_event = threading.Event()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try: 
            print ("Socket successfully created")
            try:
                s.connect((HOST,PORT))
                print("connection created")
                threads.append(threading.Thread(target=sender,args=(s,stop_event)))
                threads.append(threading.Thread(target=receiver,args=(s,stop_event)))

                for t in threads:
                    t.start()  

                stop_event.wait()

            except TimeoutError:
                print("timeout")

            except KeyboardInterrupt:
                stop_event.set()
                # print("Sender alive:", threads[0].is_alive())
                # print("Receiver alive:", threads[1].is_alive())
            
            s.shutdown(socket.SHUT_RDWR)
            
            for t in threads:
                t.join()
            s.close()

        except socket.error as err: 
            print ("socket creation failed with error %s" %(err))

if __name__ == "__main__":
    main()