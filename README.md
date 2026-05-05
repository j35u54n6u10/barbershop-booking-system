
- **SQLite 3**: Sistema de base de datos relacional embebido

## 📂 Estructura del Proyecto

barbershop-booking-system/
│
├── app.py                  # Aplicación principal Flask
├── models.py               # Modelos de base de datos (Usuario, Cita)
├── forms.py                # Formularios WTForms (Login, Registro, Citas)
│
├── templates/              # Plantillas HTML
│   ├── base.html          # Plantilla base con navegación
│   ├── index.html         # Página principal
│   ├── login.html         # Inicio de sesión
│   ├── register.html      # Registro de usuarios
│   ├── agendar_cita.html  # Formulario de agendamiento
│   ├── mis_citas.html     # Historial del cliente
│   └── admin_citas.html   # Panel administrativo
│
├── static/                 # Archivos estáticos
│   └── style.css          # Estilos personalizados
│
├── barberia.db            # Base de datos SQLite (generada automáticamente)
└── README.md              # Este archivo
