import os
import re
import time

import requests
from dotenv import load_dotenv

load_dotenv()


class LLMCallError(Exception):
    """Fallo al obtener respuesta del proveedor LLM (sin exponer JSON de error crudo)."""


_RETRY_AGAIN_RE = re.compile(r"([\d.]+)\s*seconds?", re.IGNORECASE)
# La cuota gratuita de Groq se agota con documentos largos seguidos (set completo): se
# respeta la espera que indica Groq y se reintenta varias veces antes de detener el lote.
_MAX_RETRY_WAIT_S = 60.0
_GROQ_RETRIES = 6


def _tiempo_reintento_groq(response) -> float:
    """Deriva el tiempo de espera (capsulado) de un 429 de Groq."""
    retry_after = response.headers.get("retry-after")
    if retry_after:
        try:
            return min(float(retry_after), _MAX_RETRY_WAIT_S)
        except ValueError:
            pass
    match = _RETRY_AGAIN_RE.search(response.text or "")
    if match:
        return min(float(match.group(1)), _MAX_RETRY_WAIT_S)
    return 20.0


class LLMClient:
    """
    Cliente unificado para conectar con modelos de lenguaje (OpenAI, Gemini, Groq).
    """

    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY", "")
        self.openai_key = os.getenv("OPENAI_API_KEY", "")
        self.gemini_key = os.getenv("GEMINI_API_KEY", "")

        # Determinar proveedor automáticamente si no está especificado
        # Sin LLM_PROVIDER se usa el proveedor cuya clave esté presente; sin ninguna clave,
        # modo demostración (los documentos quedan marcados como no válidos, S-3).
        default_provider = next(
            (
                nombre
                for nombre, clave in (
                    ("groq", self.groq_key),
                    ("openai", self.openai_key),
                    ("gemini", self.gemini_key),
                )
                if clave
            ),
            "simulado",
        )
        self.provider = os.getenv("LLM_PROVIDER", default_provider).lower()

    def _simular(self, prompt, sistema):
        return (
            "[Contenido generado automáticamente por el Agente SG-SST "
            "(Modo Simulación Inteligente)]\n\n"
            f"Prompt procesado:\n{prompt[:300]}...\n\n"
            "(Para activar llamadas reales a LLM, configure GROQ_API_KEY, "
            "OPENAI_API_KEY o GEMINI_API_KEY en el archivo .env)."
        )

    def generar_texto(
        self, prompt, sistema="Eres un experto consultor en SG-SST bajo normatividad colombiana."
    ):
        """
        Genera texto con el proveedor configurado en `LLM_PROVIDER`.

        Hallazgo 5.22 / CE-8: si el proveedor real falla (límite de tasa, timeout, clave
        ausente o inválida) se lanza `LLMCallError` con un mensaje para el usuario; nunca
        se devuelve texto de relleno. El texto simulado solo se usa cuando el proveedor
        configurado es explícitamente `simulado` (demostraciones sin clave de API).
        """
        if self.provider == "simulado":
            return self._simular(prompt, sistema)

        llamadas = {
            "groq": ("GROQ_API_KEY", self.groq_key, self._llamar_groq),
            "openai": ("OPENAI_API_KEY", self.openai_key, self._llamar_openai),
            "gemini": ("GEMINI_API_KEY", self.gemini_key, self._llamar_gemini),
        }
        if self.provider not in llamadas:
            raise LLMCallError(
                f"Proveedor de IA desconocido: LLM_PROVIDER={self.provider!r}. "
                "Use groq, openai, gemini o simulado en el archivo .env."
            )
        variable, clave, llamar = llamadas[self.provider]
        if not clave:
            raise LLMCallError(
                f"El proveedor de IA es {self.provider}, pero falta {variable} en el archivo .env. "
                "Configure la clave o use LLM_PROVIDER=simulado para una demostración."
            )
        return llamar(prompt, sistema)

    def _llamar_groq(self, prompt, sistema):
        headers = {"Authorization": f"Bearer {self.groq_key}", "Content-Type": "application/json"}
        payload = {
            "model": "openai/gpt-oss-120b",
            "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": prompt}],
            "temperature": 0.3,
        }
        detalle = "error desconocido"
        for intento in range(_GROQ_RETRIES):
            try:
                response = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=60,
                )
                if response.status_code == 200:
                    contenido = response.json().get("choices", [{}])[0].get("message", {}).get("content")
                    if contenido:
                        return contenido
                    detalle = "respuesta sin contenido"
                elif response.status_code == 429:
                    detalle = "límite de tasa (429)"
                    if intento == _GROQ_RETRIES - 1:
                        break  # último intento: no tiene sentido esperar para luego fallar
                    espera = _tiempo_reintento_groq(response)
                    print(
                        f"[Agente IA] Groq alcanzó el límite de tasa; reintento en {espera:.0f}s "
                        f"(intento {intento + 1}/{_GROQ_RETRIES})."
                    )
                    time.sleep(espera)
                    continue
                else:
                    detalle = f"HTTP {response.status_code}"
            except requests.exceptions.Timeout:
                detalle = "timeout (60s)"
            except requests.exceptions.RequestException as e:
                detalle = f"error de conexión: {e}"
            break
        raise LLMCallError(
            f"Groq devolvió un error ({detalle}) y no se generó contenido. "
            "Intente nuevamente en unos minutos; si persiste, revise la clave GROQ_API_KEY."
        )

    def _llamar_openai(self, prompt, sistema):
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.openai_key)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "system", "content": sistema}, {"role": "user", "content": prompt}],
                temperature=0.3,
            )
            return response.choices[0].message.content
        except Exception as e:
            raise LLMCallError(
                f"OpenAI devolvió un error y no se generó contenido: {e}. "
                "Intente nuevamente en unos segundos o active el modo simulado."
            ) from e

    def _llamar_gemini(self, prompt, sistema):
        """API REST de Gemini (sin la librería google-generativeai, descontinuada)."""
        modelo = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        payload = {
            "systemInstruction": {"parts": [{"text": sistema}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.3},
        }
        try:
            response = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                headers={"x-goog-api-key": self.gemini_key, "Content-Type": "application/json"},
                json=payload,
                timeout=60,
            )
        except requests.exceptions.RequestException as e:
            raise LLMCallError(f"Gemini no respondió ({type(e).__name__}). Intente nuevamente.") from e
        if response.status_code != 200:
            raise LLMCallError(
                f"Gemini devolvió un error (HTTP {response.status_code}) y no se generó contenido. "
                "Revise la clave GEMINI_API_KEY y el modelo GEMINI_MODEL."
            )
        try:
            return response.json()["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, ValueError) as e:
            raise LLMCallError("Gemini respondió sin contenido.") from e
