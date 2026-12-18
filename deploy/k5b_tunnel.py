"""Fixed local byte transport for Docker Desktop internal networks. TLS terminates at NGINX."""
import socket,struct,sys,threading,subprocess,contextlib,itertools,os
from pathlib import Path
HEADER=struct.Struct('!II')
PORTS=(18080,18443)
START=100000
class Channel:
    def __init__(self,reader,writer):
        self.reader,self.writer=reader,writer
        self.peers={}
        self.lock=threading.Lock()
    def send(self,idx,body=b'',control=0):
        with self.lock:
            self.writer.write(HEADER.pack(idx,control or len(body))+body)
            self.writer.flush()
    def pump(self,idx,sock):
        try:
            while body:=sock.recv(32768):self.send(idx,body)
        except OSError:pass
        finally:
            self.peers.pop(idx,None)
            sock.close()
            try:self.send(idx)
            except (OSError,ValueError):pass
    def add(self,idx,sock):
        self.peers[idx]=sock
        threading.Thread(target=self.pump,args=(idx,sock),daemon=True).start()
    def read(self,n):
        data=b''
        while len(data)<n:
            block=self.reader.read(n-len(data))
            if not block:raise EOFError()
            data+=block
        return data
    def receive(self,remote=False):
        try:
            while True:
                i,n=HEADER.unpack(self.read(8))
                if remote and n-START in PORTS:
                    try:self.add(i,socket.create_connection(('127.0.0.1',n-START),100))
                    except OSError:self.send(i)
                    continue
                if n>32768:raise ValueError()
                buf=self.read(n)
                sock=self.peers.get(i)
                if sock:
                    try:
                        if n:sock.sendall(buf)
                        else:sock.shutdown(socket.SHUT_RDWR)
                    except OSError:pass
        except (EOFError,OSError,ValueError):return
if __name__=='__main__':
    Channel(sys.stdin.buffer,sys.stdout.buffer).receive(True)
@contextlib.contextmanager
def tunnel(cli,env,api):
    with contextlib.ExitStack() as cleanup:
        listeners=[]
        for port in PORTS:
            s=cleanup.enter_context(socket.socket())
            s.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
            s.bind(('127.0.0.1',port))
            s.listen(32)
            listeners.append(s)
        remote=Path(__file__).read_text().split('@contextlib.contextmanager')[0]
        proc=subprocess.Popen([str(cli),'exec','-i',api,'python','-u','-c',remote],env=env,
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        channel=Channel(proc.stdout,proc.stdin)
        threading.Thread(target=channel.receive,daemon=True).start()
        ids=itertools.count(1)
        def accept(sock,port):
            try:
                while proc.poll() is None:
                    client,_=sock.accept()
                    if len(channel.peers)>=48:client.close();continue
                    idx=next(ids)
                    channel.send(idx,control=START+port)
                    channel.add(idx,client)
            except (OSError,ValueError):pass
        for sock,port in zip(listeners,PORTS):
            threading.Thread(target=accept,args=(sock,port),daemon=True).start()
        try:yield
        finally:
            for sock in listeners:sock.close()
            for sock in list(channel.peers.values()):
                try:sock.shutdown(socket.SHUT_RDWR)
                except OSError:pass
            proc.stdin.close()
            try:proc.wait(5)
            except subprocess.TimeoutExpired:proc.terminate();proc.wait()
            proc.stdout.close()

