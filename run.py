#!/usr/bin/env python
"""
Script para iniciar o servidor WebCam Streamer
"""

import os
import sys


def main():
    print("\n" + "=" * 60)
    print("  🚀 INICIANDO WEBCAM STREAMER")
    print("=" * 60)

    # Verificar se as dependências estão instaladas
    try:
        import flask
        import flask_socketio
        print("✅ Dependências encontradas")
    except ImportError:
        print("❌ Dependências não encontradas!")
        print("\n📦 Instalando dependências...")
        os.system(f"{sys.executable} -m pip install -r requirements.txt")
        print("\n✅ Dependências instaladas!")

    # Importar e executar o app
    from app import app, socketio

    print("\n🎥 Servidor iniciado em: http://127.0.0.1:5000")
    print("📱 Para conectar o celular, acesse: http://127.0.0.1:5000/camera")
    print("\n⚠️  Pressione CTRL+C para parar\n")

    socketio.run(
        app,
        host="127.0.0.1",
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True
    )


if __name__ == "__main__":
    main()