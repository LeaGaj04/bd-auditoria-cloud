import csv
import io
import json
import logging
import os
import azure.functions as func
from azure.data.tables import TableServiceClient
from azure.storage.queue import QueueClient

UMBRAL_ALERTA = 1_000_000

app = func.FunctionApp()

@app.blob_trigger(
    arg_name="myblob",
    path="cartolas-entrada/{name}",
    connection="AzureWebJobsStorage",
    source="EventGrid",
)
def procesar_cartola_bd(myblob: func.InputStream):
    logging.info(f"Procesando archivo: {myblob.name} ({myblob.length} bytes)")

    conn_str = os.environ["AzureWebJobsStorage"]
    table_client = TableServiceClient.from_connection_string(conn_str).get_table_client("MovimientosAuditados")
    queue_client = QueueClient.from_connection_string(conn_str, "alertas-fraude-bd")

    contenido = myblob.read().decode("utf-8")
    lector = csv.DictReader(io.StringIO(contenido))

    procesados = 0
    alertas = 0

    for fila in lector:
        id_tx = fila.get("id_tx", "").strip()
        cuenta = fila.get("cuenta", "").strip()
        tipo = fila.get("tipo", "").strip()
        fecha = fila.get("fecha", "").strip()

        try:
            monto = float(fila.get("monto", "0"))
        except ValueError:
            logging.warning(f"Fila inválida ignorada (monto no numérico): {fila}")
            continue

        if not id_tx or monto <= 0:
            logging.warning(f"Fila con datos incompletos o monto <= 0 ignorada: {fila}")
            continue

        estado = "OK"
        if monto >= UMBRAL_ALERTA:
            estado = "ALERTA_MONTO_ALTO"
            alertas += 1
            alerta_msg = json.dumps({
                "id_tx": id_tx,
                "cuenta": cuenta,
                "monto": monto,
                "motivo": "Monto supera umbral de auditoría",
                "archivo": myblob.name,
            })
            queue_client.send_message(alerta_msg)

        entidad = {
            "PartitionKey": cuenta,
            "RowKey": id_tx,
            "Monto": monto,
            "Tipo": tipo,
            "Fecha": fecha,
            "EstadoRevision": estado,
            "ArchivoOrigen": myblob.name,
        }
        table_client.upsert_entity(entity=entidad)
        procesados += 1

    logging.info(f"Finalizado: {procesados} movimientos guardados, {alertas} alertas enviadas.")

@app.route(route="test_bd", auth_level=func.AuthLevel.ANONYMOUS)
def test_bd(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse("OK - Python 3.11 funcionando en func-bd-auditoria-2026!", status_code=200)