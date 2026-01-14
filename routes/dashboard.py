# routes/dashboard.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db
from models.evento import Evento
from models.partecipazione import Partecipazione
from config import Config
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@dashboard_bp.route('/')
@login_required
def index():
    """Dashboard principale dell'utente"""
    
    # Calcola statistiche
    total_eventi = Partecipazione.query.filter_by(user_id=current_user.id).count()
    progresso = current_user.get_progresso_livello()
    exp_per_prossimo = Config.exp_per_prossimo_livello(current_user.tabl_exp)
    
    # Eventi recenti
    partecipazioni_recenti = (Partecipazione.query
                             .filter_by(user_id=current_user.id)
                             .order_by(Partecipazione.data_partecipazione.desc())
                             .limit(5)
                             .all())
    
    # Prossimi eventi disponibili
    prossimi_eventi = (Evento.query
                      .filter(Evento.data_evento > datetime.utcnow())
                      .order_by(Evento.data_evento.asc())
                      .limit(3)
                      .all())
    
    now = datetime.utcnow()
    return render_template('dashboard.html',
                         total_eventi=total_eventi,
                         progresso=progresso,
                         exp_per_prossimo=exp_per_prossimo,
                         partecipazioni_recenti=partecipazioni_recenti,
                         prossimi_eventi=prossimi_eventi,
                         now=now)

@dashboard_bp.route('/profilo')
@login_required
def profilo():
    """Pagina profilo utente"""
    return render_template('profilo.html', user=current_user)

@dashboard_bp.route('/eventi')
@login_required
def miei_eventi():
    """Lista eventi a cui l'utente ha partecipato"""
    partecipazioni = (Partecipazione.query
                     .filter_by(user_id=current_user.id)
                     .order_by(Partecipazione.data_partecipazione.desc())
                     .all())

    return render_template('miei_eventi.html', partecipazioni=partecipazioni)

@dashboard_bp.route('/disiscriviti', methods=['POST'])
@login_required
def disiscriviti():
    if current_user.ruolo == 'founder' or current_user.is_admin:
        flash('Founder/Admin non possono disiscriversi.', 'warning')
        return redirect(url_for('dashboard.profilo'))

    # Reset membership
    current_user.ha_pagato = False
    current_user.data_scadenza = None
    current_user.payment_status = 'pending'

    # Rimuovi tutte partecipazioni
    Partecipazione.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()

    flash('Disiscritto con successo! Puoi riabbonarti da Profilo.', 'success')
    return redirect(url_for('dashboard.profilo'))

@dashboard_bp.route('/membership/renew', methods=['POST'])
@login_required
def renew_membership():
    if current_user.ruolo == 'founder' or current_user.is_admin:
        flash('Founder/Admin non necessitano renew.', 'info')
        return redirect(url_for('dashboard.index'))

    if current_user.data_scadenza:
        giorni_restanti = (current_user.data_scadenza - datetime.utcnow()).days
    else:
        giorni_restanti = 999  # Se mai usata

    if giorni_restanti > 30:
        flash(f'Renew possibile solo ultimi 30gg (mancano {giorni_restanti}gg).', 'warning')
        return redirect(url_for('dashboard.index'))

    # TODO: Integra Stripe checkout qui
    current_user.ha_pagato = True
    if current_user.data_scadenza:
        current_user.data_scadenza += timedelta(days=365)
    else:
        current_user.data_scadenza = datetime.utcnow() + timedelta(days=365)
    current_user.payment_status = 'completed'
    db.session.commit()

    flash('✅ Membership rinnovata +365gg!', 'success')
    return redirect(url_for('dashboard.index'))
