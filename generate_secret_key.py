#!/usr/bin/env python3
"""
Script para generar SECRET_KEY segura para JWT.
Uso: python generate_secret_key.py
"""
import secrets

if __name__ == "__main__":
    # Generar una clave de 64 caracteres (muy segura)
    secret_key = secrets.token_urlsafe(64)
    
    print("=" * 80)
    print("🔐 SECRET_KEY GENERADA EXITOSAMENTE")
    print("=" * 80)
    print()
    print("Copia la siguiente clave y pégala en tu archivo .env:")
    print()
    print(f"SECRET_KEY={secret_key}")
    print()
    print("=" * 80)
    print("⚠️  IMPORTANTE:")
    print("   - NO compartas esta clave públicamente")
    print("   - Esta clave es ÚNICA, no la reutilices")
    print("   - Guárdala en un lugar seguro")
    print("=" * 80)
