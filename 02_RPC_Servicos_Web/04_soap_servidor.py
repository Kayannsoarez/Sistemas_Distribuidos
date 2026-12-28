from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

from termostato import Termostato

# API SOAP: toda mensagem é um XML dentro de um Envelope, sempre por POST e
# sempre no mesmo endereço. O contrato é o WSDL, que o servidor entrega em ?wsdl.

PORT = 6104
WSDL = Path(__file__).parent / 'termostato.wsdl'
SOAP = 'http://schemas.xmlsoap.org/soap/envelope/'
NS = 'urn:termostato'

termostato = Termostato()


def envelope(corpo):
    return (f'<?xml version="1.0" encoding="UTF-8"?>'
            f'<soap:Envelope xmlns:soap="{SOAP}"><soap:Body>{corpo}</soap:Body></soap:Envelope>')


# Recebe o XML do pedido e devolve o código HTTP e o XML da resposta
def executar(xml):
    try:
        pedido = ET.fromstring(xml).find(f'{{{SOAP}}}Body')[0]
        if pedido.tag == f'{{{NS}}}Ler':
            operacao, leitura = 'Ler', termostato.ler()
        elif pedido.tag == f'{{{NS}}}MudarAlvo':
            alvo = int(pedido.findtext(f'{{{NS}}}alvo', ''))
            operacao, leitura = 'MudarAlvo', termostato.mudar_alvo(alvo)
        else:
            raise ValueError('operação não existe')
    except (ET.ParseError, TypeError, IndexError, ValueError) as erro:
        # No SOAP o erro também é uma mensagem: o Fault
        return 500, envelope(f'<soap:Fault><faultcode>soap:Client</faultcode>'
                             f'<faultstring>{escape(str(erro))}</faultstring></soap:Fault>')

    campos = ''.join(f'<{nome}>{valor}</{nome}>' for nome, valor in leitura.items())
    return 200, envelope(f'<{operacao}Resposta xmlns="{NS}">{campos}</{operacao}Resposta>')


class Servidor(BaseHTTPRequestHandler):

    def responder(self, codigo, corpo):
        self.send_response(codigo)
        self.send_header('Content-Type', 'text/xml; charset=utf-8')
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == '/?wsdl':
            self.responder(200, WSDL.read_bytes())
        else:
            self.send_error(404)

    def do_POST(self):
        tamanho = int(self.headers.get('Content-Length', 0))
        codigo, xml = executar(self.rfile.read(tamanho))
        self.responder(codigo, xml.encode('utf-8'))


if __name__ == '__main__':
    print(f'--- Servidor SOAP na porta {PORT} --- (contrato em http://127.0.0.1:{PORT}/?wsdl)')
    try:
        ThreadingHTTPServer(('127.0.0.1', PORT), Servidor).serve_forever()
    except KeyboardInterrupt:
        print('Servidor encerrado.')
