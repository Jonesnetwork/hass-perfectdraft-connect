"""Experimental v2 response adapter; verification must come from a supported flow."""
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AuthTokens:
    access_token: str = field(repr=False)
    id_token: str = field(repr=False)
    refresh_token: str = field(repr=False)
    expires_in: int

    @classmethod
    def from_response(cls, data: Any) -> 'AuthTokens':
        """Validate the observed v2 response without logging credentials."""
        if not isinstance(data, dict):
            raise ValueError('Invalid authentication response')
        keys = ('accessToken', 'idToken', 'refreshToken')
        if not all(isinstance(data.get(k), str) and data[k].strip() for k in keys):
            raise ValueError('Authentication response missing tokens')
        expiry = data.get('expiresIn')
        if type(expiry) is not int or expiry <= 0:
            raise ValueError('Invalid token expiry')
        if str(data.get('tokenType', '')).lower() != 'bearer':
            raise ValueError('Unsupported token type')
        return cls(*(data[k] for k in keys), expiry)

    def apply(self, client: Any) -> None:
        """Pass validated tokens to the existing API client."""
        client.set_tokens(access_token=self.access_token, id_token=self.id_token,
                          refresh_token=self.refresh_token)
