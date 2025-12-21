from env.load import RABBITMQ_QUEUE, RABBITMQ_URL
import json
import pika
from services.assinatura import AssinaturaService

params = pika.URLParameters(RABBITMQ_URL)
connection = pika.BlockingConnection(params)
channel = connection.channel()

def callback(ch, method, properties, body):
    try:
        message = json.loads(body)
        print("📩 Evento recebido:", message)

        data = message["data"]

        status_externo = data["status"]
        assinatura_id = data["assinatura_id"]
        
        status_possiveis = { "PAGA": "ATIVA", "CANCELADA": "CANCELADA", "PENDENTE": "PENDENTE" }

        if status_externo in status_possiveis:
            status = status_possiveis[status_externo]

        AssinaturaService.atualizar_status(assinatura_id, status)

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print("❌ Erro ao processar mensagem:", e)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

channel.basic_qos(prefetch_count=1)

channel.basic_consume(
    queue=RABBITMQ_QUEUE,
    on_message_callback=callback,
)

print("🎧 Aguardando eventos da fila...")
channel.start_consuming()