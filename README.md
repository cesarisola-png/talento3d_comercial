# Talento 3D — Análisis DISC Comercial

Herramienta de análisis de fit entre perfil DISC de un candidato y las aptitudes comerciales requeridas por un puesto.

## Funcionalidades

- Comparador visual DISC vs. aptitudes comerciales (Cazador, Desarrollador, Negociador, Habilidades)
- Presets de puesto: Hunter, KAM, Consultor, Inside Sales, Personalizado
- Análisis de brechas con barras de progreso y línea de requerimiento
- Análisis narrativo completo generado por IA (Claude)
- Exportación a PDF desde el browser

## Deploy en Streamlit Cloud

1. Subir este repo a GitHub (público o privado)
2. Ir a [share.streamlit.io](https://share.streamlit.io)
3. Conectar el repo, elegir `app.py` como archivo principal
4. En **Settings → Secrets**, agregar:

```toml
ANTHROPIC_API_KEY = "sk-ant-api03-..."
```

5. Deploy — la app queda en `https://[usuario]-[repo]-app-[hash].streamlit.app`

## Estructura

```
talento3d-comercial/
├── app.py           # App principal
├── requirements.txt # Dependencias
└── README.md
```

## Créditos

Desarrollado por Lic. César Isola — Talento 3D  
Descubrimos · Diseñamos · Desarrollamos
