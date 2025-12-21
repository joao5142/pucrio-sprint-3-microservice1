import os

PORT = int(os.getenv("PORT", 3001))
MICROSERVICE2_URL = os.getenv("MICROSERVICE2_URL", "0.0.0.0")
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "0.0.0.0")
RABBITMQ_QUEUE = os.getenv("RABBITMQ_QUEUE", "assinatura.cobranca-status.queue")
