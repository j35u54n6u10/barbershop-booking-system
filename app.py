from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from models import db, Usuario, Cita
from forms import LoginForm, RegistroForm, CitaForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'clave-secreta-barberia-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///barberia.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# Crear base de datos y usuario admin
with app.app_context():
    db.create_all()
    
    # Verificar si existe el admin, si no, crearlo
    admin = Usuario.query.filter_by(email='simonmontilla@gmail.com').first()
    if not admin:
        admin = Usuario(
            nombre='Simón Montilla',
            email='simonmontilla@gmail.com',
            telefono='04241234567',
            password=generate_password_hash('1234'),
            es_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print('Usuario administrador creado exitosamente')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('mis_citas'))
    
    form = RegistroForm()
    if form.validate_on_submit():
        # Verificar si el email ya existe
        usuario_existente = Usuario.query.filter_by(email=form.email.data).first()
        if usuario_existente:
            flash('Este correo electrónico ya está registrado.', 'danger')
            return redirect(url_for('register'))
        
        nuevo_usuario = Usuario(
            nombre=form.nombre.data,
            email=form.email.data,
            telefono=form.telefono.data,
            password=generate_password_hash(form.password.data),
            es_admin=False
        )
        db.session.add(nuevo_usuario)
        db.session.commit()
        
        flash('Registro exitoso. Ya puedes iniciar sesión.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.es_admin:
            return redirect(url_for('admin_citas'))
        return redirect(url_for('mis_citas'))
    
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(email=form.email.data).first()
        
        if usuario and check_password_hash(usuario.password, form.password.data):
            login_user(usuario)
            flash(f'Bienvenido {usuario.nombre}!', 'success')
            
            if usuario.es_admin:
                return redirect(url_for('admin_citas'))
            return redirect(url_for('mis_citas'))
        else:
            flash('Credenciales incorrectas. Verifica tu email y contraseña.', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión exitosamente.', 'info')
    return redirect(url_for('index'))

@app.route('/agendar-cita', methods=['GET', 'POST'])
@login_required
def agendar_cita():
    if current_user.es_admin:
        flash('Los administradores no pueden agendar citas como clientes.', 'warning')
        return redirect(url_for('admin_citas'))
    
    form = CitaForm()
    if form.validate_on_submit():
        # Verificar disponibilidad (opcional, se puede mejorar)
        cita_existente = Cita.query.filter_by(
            fecha=form.fecha.data,
            hora=form.hora.data,
            estado='Pendiente'
        ).first()
        
        if cita_existente:
            flash('Esta hora ya está ocupada. Por favor elige otro horario.', 'warning')
            return redirect(url_for('agendar_cita'))
        
        nueva_cita = Cita(
            usuario_id=current_user.id,
            fecha=form.fecha.data,
            hora=form.hora.data,
            servicio=form.servicio.data,
            notas=form.notas.data,
            estado='Pendiente'
        )
        db.session.add(nueva_cita)
        db.session.commit()
        
        flash('Cita agendada exitosamente!', 'success')
        return redirect(url_for('mis_citas'))
    
    return render_template('agendar_cita.html', form=form)

@app.route('/mis-citas')
@login_required
def mis_citas():
    if current_user.es_admin:
        return redirect(url_for('admin_citas'))
    
    # Obtener solo las citas del usuario actual
    citas = Cita.query.filter_by(usuario_id=current_user.id).order_by(Cita.fecha.desc(), Cita.hora.desc()).all()
    return render_template('mis_citas.html', citas=citas)

@app.route('/cancelar-cita/<int:cita_id>')
@login_required
def cancelar_cita(cita_id):
    cita = Cita.query.get_or_404(cita_id)
    
    # Verificar que la cita pertenece al usuario actual (si no es admin)
    if not current_user.es_admin and cita.usuario_id != current_user.id:
        flash('No tienes permiso para cancelar esta cita.', 'danger')
        return redirect(url_for('mis_citas'))
    
    if cita.estado == 'Cancelada':
        flash('Esta cita ya está cancelada.', 'warning')
    else:
        cita.estado = 'Cancelada'
        db.session.commit()
        flash('Cita cancelada exitosamente.', 'info')
    
    if current_user.es_admin:
        return redirect(url_for('admin_citas'))
    return redirect(url_for('mis_citas'))

@app.route('/admin/citas')
@login_required
def admin_citas():
    if not current_user.es_admin:
        flash('No tienes permisos de administrador.', 'danger')
        return redirect(url_for('mis_citas'))
    
    # Filtro por estado
    filtro_estado = request.args.get('estado', 'Todas')
    
    if filtro_estado == 'Todas':
        citas = Cita.query.order_by(Cita.fecha.desc(), Cita.hora.desc()).all()
    else:
        citas = Cita.query.filter_by(estado=filtro_estado).order_by(Cita.fecha.desc(), Cita.hora.desc()).all()
    
    return render_template('admin_citas.html', citas=citas, filtro_actual=filtro_estado)

@app.route('/admin/completar-cita/<int:cita_id>')
@login_required
def completar_cita(cita_id):
    if not current_user.es_admin:
        flash('No tienes permisos de administrador.', 'danger')
        return redirect(url_for('mis_citas'))
    
    cita = Cita.query.get_or_404(cita_id)
    cita.estado = 'Realizada'
    db.session.commit()
    
    flash('Cita marcada como realizada.', 'success')
    return redirect(url_for('admin_citas'))

if __name__ == '__main__':
    app.run(debug=True)