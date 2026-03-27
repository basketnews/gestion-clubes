# Rediseno UI

## Vision

La interfaz de Gestion de Clubes debe sentirse premium, moderna y serena.
La referencia conceptual es una mezcla entre producto digital cuidado, institucion deportiva y simplicidad editorial.

Objetivo:

- sitio publico aspiracional e institucional
- panel del socio claro, personal y confiable
- panel admin operativo, sobrio y premium

## Principios

1. Claridad antes que decoracion
2. Bootstrap como estructura, no como identidad visual
3. Espacio, tipografia y jerarquia como base del look premium
4. Colores medidos, sin saturacion ni ruido visual
5. Un mismo sistema visual para sitio, socio y admin
6. Desktop y mobile deben sentirse diseñados, no parchados

## Direccion visual

- Concepto interno: `Athletic Calm`
- Sensacion: premium deportivo sereno
- Inspiracion: precision visual tipo Apple sin copiar su lenguaje literal
- Estetica: superficies claras, sombras suaves, radios amplios, tipografia editorial + UI limpia

## Paleta

- `--canvas`: `#f5f3ee`
- `--surface`: `#fcfbf8`
- `--surface-2`: `#f0ede7`
- `--line`: `#ddd7cd`
- `--ink`: `#1f252d`
- `--ink-soft`: `#5f6a76`
- `--primary`: `#355c7d`
- `--primary-2`: `#27455f`
- `--accent`: `#7aa08d`
- `--warning`: `#c89b5d`
- `--danger`: `#b45d5d`
- `--success`: `#6f9480`

## Tipografia

- Titulos: `Cormorant Garamond`
- Interfaz y cuerpo: `Manrope`

## Tokens

- Radio grande cards: `24px`
- Radio elementos UI: `16px`
- Shadow soft: `0 10px 30px rgba(31, 37, 45, 0.06)`
- Shadow elevated: `0 18px 50px rgba(31, 37, 45, 0.10)`
- Escala de espacio: `8 / 12 / 16 / 24 / 32 / 48 / 72 / 96`

## Componentes base

- navbar publica sticky, liviana y premium
- footer institucional sobrio
- cards editoriales para home
- metric cards para dashboards
- toolbar de filtros para admin
- tablas refinadas y legibles
- formularios suaves y espaciados
- badges de estado discretos
- alerts como notices premium
- empty states claros y humanos

## Pantallas ancla

1. `templates/public_site/home.html`
2. `templates/account/dashboard.html`
3. `templates/account/cuota.html`
4. `templates/admin_panel/dashboard.html`
5. `templates/admin_panel/cuotas_list.html`
6. `templates/admin_panel/socios_list.html`

## Orden de implementacion

1. `static/css/styles.css`
2. `templates/base.html`
3. `templates/partials/navbar.html`
4. `templates/partials/footer.html`
5. `templates/admin_panel/base.html`
6. `templates/public_site/home.html`
7. `templates/account/dashboard.html`
8. `templates/account/cuota.html`
9. `templates/admin_panel/dashboard.html`
10. `templates/admin_panel/cuotas_list.html`
11. `templates/admin_panel/socios_list.html`
12. resto de pantallas secundarias

## Responsive

- En mobile, la jerarquia debe mantenerse con stacking claro
- Los CTAs principales deben quedar siempre visibles
- Las tablas admin deben degradar con scroll horizontal controlado y toolbar apilado

## Criterios de aceptacion

- el sitio no se ve como Bootstrap default
- la home transmite calidad institucional
- `mi-panel` se siente personal y claro
- `admin-panel` se siente herramienta pro y legible
- el sistema visual es coherente entre todas las areas
- el diseño mantiene buena lectura y uso en mobile
