from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DateField, TimeField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo

class RegistroForm(FlaskForm):
    nombre = StringField('Nombre completo', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Correo electrónico', validators=[DataRequired(), Email()])
    telefono = StringField('Teléfono', validators=[DataRequired(), Length(min=10, max=20)])
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=4)])
    confirmar_password = PasswordField('Confirmar contraseña', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Registrarse')

class LoginForm(FlaskForm):
    email = StringField('Correo electrónico', validators=[DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Iniciar sesión')

class CitaForm(FlaskForm):
    SERVICIOS = [
        ('Corte de Cabello Clásico', 'Corte de Cabello Clásico'),
        ('Corte Degradado (Fade)', 'Corte Degradado (Fade)'),
        ('Corte y Barba', 'Corte y Barba'),
        ('Afeitado Tradicional', 'Afeitado Tradicional'),
        ('Arreglo de Barba', 'Arreglo de Barba'),
        ('Corte Infantil', 'Corte Infantil'),
        ('Diseño de Cejas', 'Diseño de Cejas'),
        ('Tratamiento Capilar', 'Tratamiento Capilar'),
        ('Tinte de Cabello', 'Tinte de Cabello'),
        ('Peinado y Styling', 'Peinado y Styling')
    ]
    
    fecha = DateField('Fecha de la cita', validators=[DataRequired()], format='%Y-%m-%d')
    hora = TimeField('Hora de la cita', validators=[DataRequired()], format='%H:%M')
    servicio = SelectField('Servicio', choices=SERVICIOS, validators=[DataRequired()])
    notas = TextAreaField('Notas adicionales (opcional)')
    submit = SubmitField('Agendar Cita')