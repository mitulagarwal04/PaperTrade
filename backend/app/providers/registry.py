import logging
from typing import List, Optional

from app.providers.base import BaseProvider, ProviderError
from app.providers.schemas import AssetPrice

logger = logging.getLogger(__name__)


class ProviderRegistry:
    """Provider registry with fallback chain support.

    Tries providers in priority order until one succeeds.
    """

    def __init__(self, providers: List[BaseProvider]):
        self.providers = sorted(providers, key=lambda p: p.priority)

    async def fetch_price(
        self,
        symbol: str,
        exchange: Optional[str] = None,
    ) -> AssetPrice:
        """Fetch price trying providers in priority order.

        Args:
            symbol: Asset symbol to fetch
            exchange: Optional exchange for provider symbol normalization

        Returns:
            AssetPrice from first successful provider

        Raises:
            ProviderError: If all providers fail
        """
        last_error = None

        for provider in self.providers:
            if not await provider.health_check():
                logger.warning(f"Provider {provider.name} unhealthy, skipping for {symbol}")
                continue

            try:
                logger.info(f"Fetching {symbol} from {provider.name}")
                price = await provider.fetch_price(symbol, exchange=exchange)
                logger.info(f"Successfully fetched {symbol} from {provider.name}")
                return price
            except ProviderError as e:
                last_error = e
                logger.warning(f"Provider {provider.name} failed for {symbol}: {e}")
                continue

        raise ProviderError(
            f"All providers failed to fetch {symbol}: {last_error}"
        )

    async def health_check_all(self) -> dict[str, bool]:
        """Check health of all providers."""
        return {p.name: await p.health_check() for p in self.providers}

    @classmethod
    def create_default(cls, settings=None) -> "ProviderRegistry":
        """Create registry with default providers."""
        from app.providers.yfinance_provider import YFinanceProvider
        from app.providers.coingecko_provider import CoinGeckoProvider
        from app.providers.alphavantage_provider import AlphaVantageProvider
        from app.providers.finnhub_provider import FinnhubProvider
        from app.utils.keyring import KeyRing
        from app.config import get_settings

        if settings is None:
            settings = get_settings()

        providers = [YFinanceProvider()]

        av_keys = KeyRing.from_env(settings.alphavantage_api_key)
        if av_keys.has_keys:
            providers.append(AlphaVantageProvider(key_ring=av_keys))

        fh_keys = KeyRing.from_env(settings.finnhub_api_key)
        if fh_keys.has_keys:
            providers.append(FinnhubProvider(key_ring=fh_keys))

        providers.append(CoinGeckoProvider(api_key=settings.coingecko_api_key))

        return cls(providers)
