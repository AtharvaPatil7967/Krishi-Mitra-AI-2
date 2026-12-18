"""Local test processes never make external socket connections."""
from app.core.loopback import install

install()
