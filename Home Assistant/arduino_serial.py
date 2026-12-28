import sys
import time


# Usado quando nenhuma porta é informada: mostra o comando em vez de enviar
class ArduinoSimulado:
    def write(self, dados):
        print('[simulado] comando enviado ao Arduino:', dados.decode())


# Abre a porta serial passada na linha de comando.
# Ex.: python smart_lamp_server.py /dev/ttyUSB0
def abrir_arduino():
    if len(sys.argv) < 2:
        print('Nenhuma porta serial informada: usando Arduino simulado.')
        return ArduinoSimulado()

    import serial
    arduino = serial.Serial(sys.argv[1], 9600)
    time.sleep(1.8)  # o Arduino reinicia quando a porta é aberta
    return arduino
