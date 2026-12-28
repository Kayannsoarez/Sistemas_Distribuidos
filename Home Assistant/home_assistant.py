from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json
import threading
import time

import grpc
import pika
# ========================== LAMPS IMPORTS ========================== #
import smart_lamp_pb2_grpc  as lamp
import smart_lamp_pb2 as lampstt
# ======================== VENTILADOR IMPORTS ======================= #
import smart_ventilador_pb2_grpc as vent
import smart_ventilador_pb2 as ventstt
# ========================= PORTAO  IMPORTS ========================= #
import smart_portao_pb2_grpc as porta
import smart_portao_pb2 as portastt
# ========================= Sensors IMPORTS ========================= #
import smart_obj_pb2 as SmartObject

PAGINA = Path(__file__).parent / 'La_pagina' / 'index.html'

# Última leitura de cada sensor e último estado conhecido de cada atuador
# (0 = desligado/fechado, 1 = ligado/aberto)
valores = {'luz': '-', 'temperatura': '-', 'campainha': '-',
           'lampada': 0, 'ventilador': 0, 'portao': 0}

# ============================ SENSORES ============================ #

# exchange do RabbitMQ -> nome do valor que ela atualiza
EXCHANGES = {'temp_log': 'temperatura', 'luz_log': 'luz', 'camp_log': 'campainha'}


# Chamada a cada mensagem recebida de qualquer sensor
def callback_sensor(ch, method, properties, body):
    sensor = SmartObject.SmartObject()
    sensor.ParseFromString(body)
    valores[EXCHANGES[method.exchange]] = sensor.data


# Publica o estado de cada atuador a cada 1 s. Os sensores são simulados e
# assinam essa exchange para reagir: com a lâmpada acesa, a luminosidade sobe.
def publicar_atuadores(connection, channel):
    for nome in ('lampada', 'ventilador', 'portao'):
        atuador = SmartObject.SmartObject(name=nome, type=SmartObject.ACTUATOR, data=str(valores[nome]))
        channel.basic_publish(exchange='atuador_log', routing_key='', body=atuador.SerializeToString())
    connection.call_later(1, lambda: publicar_atuadores(connection, channel))


# Consome as filas dos sensores (roda em thread separada).
# Se o RabbitMQ estiver fora do ar, tenta de novo a cada 5 s.
def consumir_sensores():
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
            channel = connection.channel()
            for exchange in EXCHANGES:
                channel.exchange_declare(exchange=exchange, exchange_type='fanout')
                fila = channel.queue_declare(queue='', exclusive=True).method.queue
                channel.queue_bind(exchange=exchange, queue=fila)
                channel.basic_consume(queue=fila, on_message_callback=callback_sensor, auto_ack=True)
            channel.exchange_declare(exchange='atuador_log', exchange_type='fanout')
            publicar_atuadores(connection, channel)
            print('Conectado ao RabbitMQ.')
            channel.start_consuming()
        except pika.exceptions.AMQPError:
            print('RabbitMQ fora do ar, tentando de novo em 5 s.')
            time.sleep(5)


# ========================= FUNCTIONS GRPC ========================= #
# Cada atuador é um servidor gRPC. O timeout evita que a página fique
# esperando para sempre por um servidor que não responde.

def grpc_luz(comm):
    with grpc.insecure_channel('127.0.0.1:50051') as client:
        stub_amigo = lamp.LampadaStub(client)
        metodo = stub_amigo.ligarLampada if comm == 1 else stub_amigo.desligarLampada
        return metodo(lampstt.LampadaStatus(), timeout=5).status


def grpc_vent(comm):
    with grpc.insecure_channel('127.0.0.1:50052') as client:
        stub_amigo = vent.VentiladorStub(client)
        metodo = stub_amigo.ligarVentilador if comm == 1 else stub_amigo.desligarVentilador
        return metodo(ventstt.VentiladorStatus(), timeout=5).status


def grpc_port(comm):
    with grpc.insecure_channel('127.0.0.1:50053') as client:
        stub_amigo = porta.PortaoStub(client)
        metodo = stub_amigo.abrirPortao if comm == 1 else stub_amigo.fecharPortao
        return metodo(portastt.PortaoStatus(), timeout=5).status


ATUADORES = {'/lampada': grpc_luz, '/ventilador': grpc_vent, '/portao': grpc_port}

# ========================== SERVIDOR HTTP ========================== #

class reqs(BaseHTTPRequestHandler):

    def responder(self, codigo, tipo, corpo):
        self.send_response(codigo)
        self.send_header('Content-Type', tipo + '; charset=utf-8')
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == '/':
            self.responder(200, 'text/html', PAGINA.read_bytes())
        elif self.path == '/values':
            self.responder(200, 'application/json', json.dumps(valores).encode('utf8'))
        else:
            self.responder(404, 'text/plain', b'not found')

    # POST /lampada, /ventilador ou /portao, com '0' ou '1' no corpo
    def do_POST(self):
        content_len = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(content_len)

        if self.path not in ATUADORES:
            self.responder(404, 'text/plain', b'not found')
        elif data not in (b'0', b'1'):
            self.responder(400, 'text/plain', b'use 0 ou 1')
        else:
            try:
                valores[self.path[1:]] = ATUADORES[self.path](int(data))
                self.responder(200, 'application/json', json.dumps(valores).encode('utf8'))
            except grpc.RpcError as erro:
                print(f'{self.path}: falha no gRPC ({erro.code().name})')
                self.responder(503, 'text/plain', b'servidor fora do ar')

    def log_message(self, formato, *args):
        pass  # sem isso, a consulta periódica da página enche o terminal


def med_server(hostName, serverPort):
    server = ThreadingHTTPServer((hostName, serverPort), reqs)
    print(f'Página em http://localhost:{serverPort}')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('Servidor encerrado.')
    finally:
        server.server_close()


if __name__ == '__main__':
    threading.Thread(target=consumir_sensores, daemon=True).start()
    med_server('0.0.0.0', 8080)
