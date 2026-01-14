# scadenza_test.py - Imposta scadenza veterano per test
from app import create_app
from models import db
from models.user import User
from datetime import datetime, timedelta

app = create_app()
with app.app_context():

    # Trova utente veteran_extra1 Luca Greco
    user = User.query.filter_by(nickname='veteran_extra1').first()

    if user:
        print(f"✅ Trovato: {user.nickname} - {user.nome} {user.cognome}")

        # Imposta scadenza a ieri
        ieri = datetime.utcnow() - timedelta(days=1)
        user.data_scadenza = ieri
        user.ha_pagato = False  # Dovrebbe essere automaticamente false per scadenza passata

        db.session.commit()

        print(f"📅 Scadenza impostata a: {ieri.strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"📊 Status: ha_pagato={user.ha_pagato}")
        print("✅ Modifiche applicate!")

    else:
        print("❌ Utente veteran_extra1 non trovato")
