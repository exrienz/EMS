from typing import Optional
import httpx
from jose import jwt
from app.config import settings


class SSOProvider:
    """Base class for SSO providers."""

    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri

    async def get_user_info(self, token: str) -> dict:
        """Get user information from the SSO provider."""
        raise NotImplementedError


class GoogleSSO(SSOProvider):
    """Google OAuth2 SSO provider."""

    def __init__(self):
        super().__init__(
            client_id=settings.SSO_CLIENT_ID_GOOGLE,
            client_secret=settings.SSO_CLIENT_SECRET_GOOGLE,
            redirect_uri=settings.SSO_REDIRECT_URI_GOOGLE
        )
        self.auth_url = "https://accounts.google.com/o/oauth2/v2/auth"
        self.token_url = "https://oauth2.googleapis.com/token"
        self.userinfo_url = "https://www.googleapis.com/oauth2/v2/userinfo"

    def get_authorization_url(self, state: str) -> str:
        """Get the Google authorization URL."""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "offline",
            "prompt": "consent"
        }
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{self.auth_url}?{query_string}"

    async def exchange_code_for_token(self, code: str) -> dict:
        """Exchange authorization code for access token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": self.redirect_uri
                }
            )
            response.raise_for_status()
            return response.json()

    async def get_user_info(self, access_token: str) -> dict:
        """Get user information from Google."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.userinfo_url,
                headers={"Authorization": f"Bearer {access_token}"}
            )
            response.raise_for_status()
            return response.json()


class OktaSSO(SSOProvider):
    """OKTA OAuth2 SSO provider."""

    def __init__(self):
        super().__init__(
            client_id=settings.SSO_CLIENT_ID_OKTA,
            client_secret=settings.SSO_CLIENT_SECRET_OKTA,
            redirect_uri=settings.SSO_REDIRECT_URI_OKTA
        )
        self.domain = settings.SSO_OKTA_DOMAIN
        self.auth_url = f"https://{self.domain}/oauth2/v1/authorize"
        self.token_url = f"https://{self.domain}/oauth2/v1/token"
        self.userinfo_url = f"https://{self.domain}/oauth2/v1/userinfo"

    def get_authorization_url(self, state: str) -> str:
        """Get the OKTA authorization URL."""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state
        }
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{self.auth_url}?{query_string}"

    async def exchange_code_for_token(self, code: str) -> dict:
        """Exchange authorization code for access token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": self.redirect_uri
                }
            )
            response.raise_for_status()
            return response.json()

    async def get_user_info(self, access_token: str) -> dict:
        """Get user information from OKTA."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.userinfo_url,
                headers={"Authorization": f"Bearer {access_token}"}
            )
            response.raise_for_status()
            return response.json()


def get_google_sso() -> Optional[GoogleSSO]:
    """Get Google SSO provider if enabled."""
    if settings.SSO_ENABLED and settings.SSO_CLIENT_ID_GOOGLE:
        return GoogleSSO()
    return None


def get_okta_sso() -> Optional[OktaSSO]:
    """Get OKTA SSO provider if enabled."""
    if settings.SSO_ENABLED and settings.SSO_CLIENT_ID_OKTA:
        return OktaSSO()
    return None
