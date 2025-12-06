import random
from typing import Optional

import redis
import resend

from app.core.config import settings

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
resend.api_key = settings.RESEND_API_KEY


class OTPService:
    OTP_TTL_SECONDS = 10 * 60  # 10 minutes

    @staticmethod
    def _otp_key(email: str) -> str:
        return f"otp:{email.lower()}"

    def generate_and_send(self, email: str) -> None:
        code = f"{random.randint(0, 999999):06d}"
        redis_client.setex(self._otp_key(email), self.OTP_TTL_SECONDS, code)

        # In production this uses Resend
        resend.Emails.send(
            {
                "from": str(settings.RESEND_FROM_EMAIL),
                "to": [email],
                "subject": "Your DocFlow AI login code",
                "text": f"Your DocFlow AI login code is: {code}\n\nThis code expires in 10 minutes.",
            }
        )

    def verify(self, email: str, code: str) -> bool:
        stored: Optional[str] = redis_client.get(self._otp_key(email))
        if not stored:
            return False
        if stored != code:
            return False
        redis_client.delete(self._otp_key(email))
        return True
