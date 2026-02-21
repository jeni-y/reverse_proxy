import socket 
from datetime import datetime
#from threading import Thread
from concurrent.futures import ThreadPoolExecutor


executor = ThreadPoolExecutor(max_workers=50)

host = "localhost"
port = 8000
buf = 10240

host_apache = "localhost"
port_apache = 8080



def extract_header(request_text, header_name):
    header_name = header_name.lower() + ":"

    for line in request_text.split("\r\n"):
        if line.lower().startswith(header_name):
            return line.split(":", 1)[1].strip()

    return "-"

def apache_style_log(client_ip, request_line, status=200, size=0, referer="-", user_agent="-"):
    now = datetime.now().strftime('%d/%b/%Y:%H:%M:%S +0530')

    log = f'{client_ip} - - [{now}] "{request_line}" {status} {size} "{referer}" "{user_agent}"'
    print(log)


#class server_thread(Thread):
        
        #def __init__(self,client,addr):
         #  Thread.__init__(self)
          #  self.client=client
           # self.addr=addr

        #def run(self):
         #   client = self.client
         #   addr = self.addr
def apache_server(client, addr):

            client.settimeout(10)
            request = client.recv(buf)
            if not request:
                client.close()
                return
            
            client_ip = addr[0]

            request_text = request.decode(errors="ignore")
            first_line = request_text.split("\r\n")[0]
            #print("RAW REQUEST:", first_line)

            referer = extract_header(request_text, "referer")
            user_agent = extract_header(request_text, "user-agent")



            s = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            s.settimeout(10)
            try:
                s.connect((host_apache,port_apache))
            except:
                  client.close()
                  return
            s.sendall(request)

            response_data = b""
            status_code = 200

            while True:
                data = s.recv(buf)
                if not data:
                    break
                response_data += data
                client.send(data)  
            try:
                header_part = response_data.split(b"\r\n")[0]
                status_code = int(header_part.split()[1])
            except:
                status_code = 200

            response_size = len(response_data)


            apache_style_log(
                client_ip,
                first_line,
                status_code,
                response_size,
                referer,
                user_agent
            )

            s.close()
            client.close()    



def start_server():
    s = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
    s.bind((host,port))
    s.listen()
    name()
    print("Server is running on port",port,"------") 

    while True:
        client,addr = s.accept()
        #t1 = server_thread(client,addr)
        #t1.start()
        executor.submit(apache_server, client, addr)
        
def name():
    print(r"""
                 ,----.         ,-.-.    ,----.                ,-,--.     ,----.             _ __                  _,.---._           ,-.--,               
  .-.,.---.   ,-.--` , \ ,--.-./=/ ,/ ,-.--` , \  .-.,.---.  ,-.'-  _\ ,-.--` , \         .-`.' ,`.  .-.,.---.   ,-.' , -  `..--.-.  /=/, .',--.-.  .-,--. 
 /==/  `   \ |==|-  _.-`/==/, ||=| -||==|-  _.-` /==/  `   \/==/_ ,_.'|==|-  _.-`        /==/, -   \/==/  `   \ /==/_,  ,  - \==\ -\/=/- / /==/- / /=/_ /  
|==|-, .=., ||==|   `.-.\==\,  \ / ,||==|   `.-.|==|-, .=., \==\  \   |==|   `.-.       |==| _ .=. |==|-, .=., |==|   .=.     \==\ `-' ,/  \==\, \/=/. /   
|==|   '='  /==/_ ,    / \==\ - ' - /==/_ ,    /|==|   '='  /\==\ -\ /==/_ ,    /       |==| , '=',|==|   '='  /==|_ : ;=:  - ||==|,  - |   \==\  \/ -/    
|==|- ,   .'|==|    .-'   \==\ ,   ||==|    .-' |==|- ,   .' _\==\ ,\|==|    .-'        |==|-  '..'|==|- ,   .'|==| , '='     /==/   ,   \   |==|  ,_/     
|==|_  . ,'.|==|_  ,`-._  |==| -  ,/|==|_  ,`-._|==|_  . ,'./==/\/ _ |==|_  ,`-._       |==|,  |   |==|_  . ,'. \==\ -    ,_ /==/, .--, - \  \==\-, /      
/==/  /\ ,  )==/ ,     /  \==\  _ / /==/ ,     //==/  /\ ,  )==\ - , /==/ ,     /       /==/ - |   /==/  /\ ,  ) '.='. -   .'\==\- \/=/ , /  /==/._/       
`--`-`--`--'`--`-----``    `--`--'  `--`-----`` `--`-`--`--' `--`---'`--`-----``        `--`---'   `--`-`--`--'    `--`--''   `--`-'  `--`   `--`-`        
""")


if __name__ == "__main__":
    start_server()
