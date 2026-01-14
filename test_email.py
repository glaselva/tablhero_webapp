from flask import Flask
from flask_mail import Mail, Message
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')

mail = Mail(app)

with app.app_context():
    try:
        msg = Message(
            subject='🎲 Test TableHero Email',
            recipients=['g.laselva@outlook.it'],  # manda a te
            sender='giuseppe.tablhero@gmail.com',
            html='<h2>Funziona! 🎉</h2><p>Flask-Mail è configurato correttamente!</p>'
        )
        mail.send(msg)
        print("✅ Email inviata! Controlla la tua inbox")
    except Exception as e:
        print(f"❌ Errore: {e}")
