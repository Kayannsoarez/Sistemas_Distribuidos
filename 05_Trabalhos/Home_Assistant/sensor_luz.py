import pika
from random import randrange
import smart_obj_pb2 as SmartObject

# --- Definição da classe serializável do sensor

sensor = SmartObject.SmartObject()
sensor.id = 2
sensor.name = 'R2D2-LUZ'
sensor.type = SmartObject.SENSOR

# --- Conexão RabbitMQ

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost'))
channel = connection.channel()

channel.exchange_declare(exchange='luz_log', exchange_type='fanout')

# --- Estado do atuador relacionado (lampada), publicado pelo Home Assistant

lampada = '0'

def callback_atuador(ch, method, properties, body):
    global lampada
    atuador = SmartObject.SmartObject()
    atuador.ParseFromString(body)
    if atuador.name == 'lampada' and atuador.data != lampada:
        lampada = atuador.data
        publicar() # a luz muda na hora, não espera o próximo envio

channel.exchange_declare(exchange='atuador_log', exchange_type='fanout')
fila = channel.queue_declare(queue='', exclusive=True).method.queue
channel.queue_bind(exchange='atuador_log', queue=fila)
channel.basic_consume(queue=fila, on_message_callback=callback_atuador, auto_ack=True)

# --- Enviando os dados

def publicar():
    if lampada == '1':
        sensor.data = str(randrange(800,850)) # lâmpada acesa
    else:
        sensor.data = str(randrange(500,550)) # só a luz ambiente
    message = sensor.SerializeToString() # Serializa todo o objeto em bytes
    channel.basic_publish(exchange='luz_log', routing_key='', body=message) # enviar para fila
    print(sensor.name, sensor.data)

try:
    while True:
        publicar()
        connection.sleep(5) # espera sem deixar a conexão com o RabbitMQ cair
except KeyboardInterrupt:
    connection.close()
