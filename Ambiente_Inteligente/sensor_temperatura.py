from random import uniform

import smart_obj_pb2 as SmartObject
from equipamento import Equipamento


# Sensor contínuo: envia uma leitura nova ao Gateway a cada 5 segundos
class SensorTemperatura(Equipamento):

    def __init__(self):
        super().__init__('Sensor de temperatura', SmartObject.SENSOR, 5)

    def ler_status(self):
        return '{:.2f} °C'.format(uniform(22, 30)) # Gera um número aleatório


if __name__ == '__main__':
    SensorTemperatura().iniciar()
