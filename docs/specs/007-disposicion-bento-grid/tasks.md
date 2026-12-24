# Tareas — Spec 007: Disposición bento grid

- [x] Crear Spec 007 y aprobarla.
- [x] Crear plan técnico (`docs/plans/007-disposicion-bento-grid-technical-plan.md`).
- [x] Cuadrícula bento del panel expandido: contexto y cuota, costo, tendencia, tokens, sesión y proyecto, recomendaciones (RF-1, RF-2).
- [x] Sin desplazamiento vertical con el tamaño por defecto (RF-3). Ver decisión de tamaño en la spec.
- [x] Historial global y diagnóstico ocultos, accesibles con controles (RF-5, RF-6, RF-7).
- [x] Costo y cuota con «No disponible» cuando no hay datos (RF-8, RF-9).
- [x] Modo compacto en bloques: contexto, tokens, cuota y estado (RF-11, RF-12).
- [x] Pruebas de la disposición (`tests/test_bento_layout.py`).
- [ ] Reorganización al redimensionar la ventana (RF-4): comprobada solo con el tamaño por defecto y el compacto; falta revisión visual en tamaños intermedios.
- [ ] Revisión visual en Windows real (captura con fuentes y DPI del usuario).
- [ ] Clipping del título «Tokens de sesión» en el bloque de tokens con las fuentes del tema.
- [ ] Indicador de estado del modo compacto: queda parcialmente tapado por los controles flotantes; revisar.
