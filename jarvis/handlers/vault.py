"""Encrypted local secret vault using Fernet symmetric encryption."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet

from jarvis.core.tools import registry

VAULT_PATH = Path(__file__).resolve().parent.parent.parent / "jarvis_vault.enc"


def _get_fernet() -> Fernet:
    key = os.getenv("JARVIS_VAULT_KEY", "")
    if not key:
        raise RuntimeError("Set JARVIS_VAULT_KEY (Fernet base64 key) in .env.")
    return Fernet(key.encode("utf-8"))


@registry.register(
    name="vault_store",
    description="Encrypt and store a sensitive secret (API key, password) in the local vault.",
    parameters={
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "secret": {"type": "string"},
        },
        "required": ["name", "secret"],
    },
)
def vault_store(name: str, secret: str) -> dict[str, Any]:
    f = _get_fernet()
    data: dict[str, str] = {}
    if VAULT_PATH.exists():
        data = json.loads(f.decrypt(VAULT_PATH.read_bytes()).decode("utf-8"))
    data[name] = secret
    VAULT_PATH.write_bytes(f.encrypt(json.dumps(data).encode("utf-8")))
    return {"status": "stored", "name": name}


@registry.register(
    name="vault_get",
    description="Retrieve a decrypted secret from the local vault.",
    parameters={
        "type": "object",
        "properties": {"name": {"type": "string"}},
        "required": ["name"],
    },
)
def vault_get(name: str) -> dict[str, Any]:
    f = _get_fernet()
    if not VAULT_PATH.exists():
        return {"error": "Vault is empty."}
    data = json.loads(f.decrypt(VAULT_PATH.read_bytes()).decode("utf-8"))
    if name not in data:
        return {"error": f"Secret '{name}' not found."}
    return {"name": name, "secret": data[name]}
