import pika
from random import uniform
import smart_obj_pb2 as SmartObject

# --- Definição da classe serializável do sensor

sensor = SmartObject.SmartObject()
sensor.id = 1
sensor.name = 'R2D2-TEMP'
sensor.type = SmartObject.SENSOR

# --- Conexão RabbitMQ

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost'))
channel = connection.channel()

channel.exchange_declare(exchange='temp_log', exchange_type='fanout')

# --- Estado do atuador relacionado (ventilador), publicado pelo Home Assistant

ventilador = '0'

def callback_atuador(ch, method, properties, body):
    global ventilador
    atuador = SmartObject.SmartObject()
    atuador.ParseFromString(body)
    if atuador.name == 'ventilador' and atuador.data != ventilador:
        ventilador = atuador.data

channel.exchange_declare(exchange='atuador_log', exchange_type='fanout')
fila = channel.queue_declare(queue='', exclusive=True).method.queue
channel.queue_bind(exchange='atuador_log', queue=fila)
channel.basic_consume(queue=fila, on_message_callback=callback_atuador, auto_ack=True)

# --- Enviando os dados

temperatura = 26

try:
    while True:
        # A temperatura muda aos poucos: anda 20% do que falta até o alvo a cada leitura
        alvo = 20 if ventilador == '1' else 26
        temperatura += (alvo - temperatura) * 0.2
        sensor.data = str(round(temperatura + uniform(-0.2, 0.2), 2)) # pequena variação aleatória
        message = sensor.SerializeToString() # Serializa todo o objeto em bytes
        channel.basic_publish(exchange='temp_log', routing_key='', body=message) # enviar para fila
        print(sensor.name, sensor.data)
        connection.sleep(3) # espera sem deixar a conexão com o RabbitMQ cair
except KeyboardInterrupt:
    connection.close()
