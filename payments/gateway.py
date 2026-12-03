import logging
from decimal import Decimal

import requests
from django.conf import settings

from payments.exceptions import GatewayError

logger = logging.getLogger(__name__)


class JuntosSeFazGateway:
    """Talks to the Juntos Se Faz API. It knows nothing about orders or the database."""

    ACTIONS = ('approve', 'cancel', 'decline', 'expire')

    ERROR_MESSAGE = 'Não foi possível falar com o serviço de pagamento. Tente novamente.'

    @classmethod
    def _post(cls, path: str, payload: dict | None = None) -> dict:
        headers = {'Authorization': f'Bearer {settings.JUNTOS_SE_FAZ_API_KEY}'}

        url = f'{settings.JUNTOS_SE_FAZ_API_URL}{path}'

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=10,
            )
            response.raise_for_status()

            return response.json()
        except (requests.RequestException, ValueError) as error:
            logger.error('Gateway request to %s failed: %s', url, error)
            raise GatewayError(cls.ERROR_MESSAGE) from error

    @classmethod
    def create_pix(cls, amount: Decimal, reference: str) -> dict:
        payload = {'amount': float(amount), 'currency': 'BRL', 'reference': reference}

        data = cls._post('/pix', payload)

        if not data.get('id') or not data.get('pix_code'):
            logger.error('Gateway answer without "id" or "pix_code": %s', data)
            raise GatewayError(cls.ERROR_MESSAGE)

        return data

    @classmethod
    def update_pix(cls, gateway_id: str, action: str) -> dict:
        """Approves, cancels, declines or expires a PIX."""
        if action not in cls.ACTIONS:
            raise ValueError(f'Invalid gateway action: {action}')

        return cls._post(f'/pix/{gateway_id}/{action}')
