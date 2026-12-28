import pika
import smart_obj_pb2 as SmartObject

# --- Definição da classe serializável do sensor

sensor = SmartObject.SmartObject()
sensor.id = 3
sensor.name = 'R2D2-CAMP'
sensor.type = SmartObject.SENSOR

# --- Conexão RabbitMQ

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost'))
channel = connection.channel()

channel.exchange_declare(exchange='camp_log', exchange_type='fanout')

# --- Enviando os dados

cont = 1
try:
    while True:
        # Simula um toque a cada 6 leituras
        if cont == 5:
            sensor.data = '1'
            cont = 0
        else:
            sensor.data = '0'
            cont += 1

        message = sensor.SerializeToString() # Serializa todo o objeto em bytes
        channel.basic_publish(exchange='camp_log', routing_key='', body=message) # enviar para fila
        print(sensor.name, sensor.data)
        connection.sleep(3) # espera sem deixar a conexão com o RabbitMQ cair
except KeyboardInterrupt:
    connection.close()
