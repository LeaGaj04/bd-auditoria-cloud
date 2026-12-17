# BD Auditoría Cloud — Pipeline Serverless en Azure



Pipeline **event-driven** (basado en eventos) desplegado en **Microsoft Azure** para la ingesta, validación y auditoría automática de cartolas bancarias en formato CSV, con detección y encolado de alertas de fraude.



> Mini proyecto cloud del ecosistema **BD (Banco Digital)** orientado a procesamiento asíncrono y arquitectura serverless.



---



## Arquitectura



```text

CSV (cartolas-entrada)

        │

        ▼

  Azure Event Grid (Microsoft.Storage.BlobCreated)

        │

        ▼

  Azure Function — Python 3.11 (Flex Consumption)

  ├── Validación de formato y montos positivos

  ├── Regla de fraude (umbral > $1.000.000)

  ├──► Azure Table Storage (`MovimientosAuditados`)

  └──► Azure Queue Storage (`alertas-fraude-bd`)

```



## Tecnologías utilizadas

* **Nube:** Microsoft Azure (Flex Consumption Plan)

* **Cómputo:** Azure Functions (Python 3.11)

* **Eventos:** Azure Event Grid (Webhook hacia runtime de Azure Functions)

* **Almacenamiento y mensajería:** Azure Blob Storage, Table Storage y Queue Storage



## Lógica de validación

Dado un archivo CSV en el contenedor `cartolas-entrada` con columnas `id_tx,cuenta,monto,tipo,fecha`:

* **Transacciones válidas (`monto > 0`):** se persisten en la tabla `MovimientosAuditados`.

  * Si `monto > 1,000,000`: se marca como `ALERTA_MONTO_ALTO` y se publica un evento JSON en la cola `alertas-fraude-bd`.

  * En caso contrario: se registra con estado `OK`.

* **Transacciones inválidas (montos negativos o texto no numérico):** se descartan automáticamente durante la validación.



## Evidencia de ejecución



### Tabla `MovimientosAuditados`

<img width="1919" height="950" alt="Cartola_Evidencia_Tablas" src="https://github.com/user-attachments/assets/fbf00839-f241-4ce3-8fe2-ad384db166ae" />




### Cola `alertas-fraude-bd`

<img width="1913" height="951" alt="Cartola_Evidencia_Cola" src="https://github.com/user-attachments/assets/22ce79dc-e101-4aa2-a4a3-faada702e0e0" />



## Estructura del proyecto

* `function_app.py`: lógica de procesamiento, validación y escritura en Table/Queue Storage.

* `requirements.txt`: dependencias de Python.

* `sample_data/cartola_prueba.csv`: archivo CSV de ejemplo para pruebas.

* `docs/`: capturas de pantalla de la ejecución en Azure.
