import requests
from django.conf import settings

BASE_URL = 'https://www.virustotal.com/api/v3'

class VirusTotalError(Exception):
    """Custom exception for VirusTotal API errors."""
    pass

def obtener_headers():
    api_key = settings.VIRUSTOTAL_API_KEY
    if not api_key:
        raise VirusTotalError("No se ha configurado la API Key de VirusTotal.")

    return {
        'x-apikey': api_key,
        'accept': 'application/json',
    }


def enviar_url(url):
    """Envía una URL a VirusTotal para su análisis."""
    endpoint = f"{BASE_URL}/urls"

    try:
        respuesta = requests.post(endpoint, headers=obtener_headers(), data={'url': url}, timeout=20,)
        respuesta.raise_for_status()
        datos = respuesta.json()
        analysis_id = datos.get('data', {}).get('id')

        if not analysis_id: 
            raise VirusTotalError("VirusTotal no devolvió un ID de análisis válido.")
        return analysis_id


    except requests.Timeout:
        raise VirusTotalError("La solicitud a VirusTotal ha excedido el tiempo de espera.")

    except requests.HTTPError as error:
        codigo = error.response.status_code
        raise VirusTotalError(f"VirusTotal respondió con un error HTTP {codigo}")

    except requests.RequestException:
        raise VirusTotalError("No fue posible establecer una conexión con VirusTotal.")

    except ValueError:
        raise VirusTotalError("VirusTotal devolvio una respuesta invalida")


def obtener_analisis(analysis_id):
    """Consulta el resultado de un analisis."""

    endpoint = f"{BASE_URL}/analyses/{analysis_id}"

    try:
        respuesta = requests.get(endpoint, headers=obtener_headers(), timeout=20)

        respuesta.raise_for_status()

        return respuesta.json().get('data', {})

    except requests.Timeout:
        raise VirusTotalError("Tiempo de espera agotado al consultar el análisis en VirusTotal.")

    except requests.HTTPError as error:
        codigo = error.response.status_code
        raise VirusTotalError(f"Error HTTP al consultar el análisis: {codigo}")

    except requests.RequestException:
        raise VirusTotalError("No fue posible consultar el análisis.")

    except ValueError:
        raise VirusTotalError("VirusTotal devolvió una respuesta inválida.")