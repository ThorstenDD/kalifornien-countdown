# -*- coding: utf-8 -*-
"""Ver- und Entschlüsselung der Beiträge.

Die Beiträge liegen im Repository verschlüsselt, damit im öffentlichen
Quelltext niemand vorblättern kann. Der Schlüssel liegt als GitHub-Secret
POST_KEY und taucht nirgends im Repository auf.
"""
import base64
import hashlib
import json

from cryptography.fernet import Fernet


def _fernet(schluessel: str) -> Fernet:
    roh = hashlib.sha256(schluessel.strip().encode('utf-8')).digest()
    return Fernet(base64.urlsafe_b64encode(roh))


def verschluesseln(daten: dict, schluessel: str) -> bytes:
    klartext = json.dumps(daten, ensure_ascii=False).encode('utf-8')
    return _fernet(schluessel).encrypt(klartext)


def entschluesseln(geheim: bytes, schluessel: str) -> dict:
    klartext = _fernet(schluessel).decrypt(geheim)
    return json.loads(klartext.decode('utf-8'))
