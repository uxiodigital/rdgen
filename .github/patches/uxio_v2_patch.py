#!/usr/bin/env python3
"""Uxio Remote Support v2: rediseño de la pantalla principal en modo «solo entrada».
Uso: python3 uxio_v2_patch.py <raíz del repo rustdesk>   (idempotente)
Solo cambia la vista cuando bind.isIncomingOnly() es true; el resto de modos queda igual."""
import sys, pathlib
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
home = root / 'flutter/lib/desktop/pages/desktop_home_page.dart'
es = root / 'src/lang/es.rs'
MARK = '// UXIO-V2'
s = home.read_text(encoding='utf-8')
if MARK in s:
    print('desktop_home_page.dart: ya parcheado')
else:
    reps = [
        ("""      Align(
        alignment: Alignment.center,
        child: loadLogo(),
      ),
      buildTip(context),
      if (!isOutgoingOnly) buildIDBoard(context),
      if (!isOutgoingOnly) buildPasswordBoard(context),""",
         """      if (!isIncomingOnly) // UXIO-V2
        Align(
          alignment: Alignment.center,
          child: loadLogo(),
        ),
      if (!isIncomingOnly) buildTip(context),
      if (!isOutgoingOnly && !isIncomingOnly) buildIDBoard(context),
      if (!isOutgoingOnly && !isIncomingOnly) buildPasswordBoard(context),
      if (isIncomingOnly) buildUxioHeader(context),
      if (isIncomingOnly) buildUxioIdCard(context),"""),
        ("""  buildRightPane(BuildContext context) {""",
         """  // UXIO-V2: cabecera con icono «u.» a la izquierda y nombre de la app
  Widget buildUxioHeader(BuildContext context) {
    final ink = Theme.of(context).textTheme.titleLarge?.color;
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 20, 20, 8),
      child: Row(
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(9),
            child: loadIcon(38),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(bind.mainGetAppNameSync(),
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                        fontSize: 15, fontWeight: FontWeight.w600, color: ink)),
                const SizedBox(height: 2),
                Text('Asistencia remota · Uxio Digital',
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                        fontSize: 12, color: ink?.withOpacity(0.55))),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // UXIO-V2: tarjeta «TU ID» con el ID grande en monoespaciada, sin contraseña
  Widget buildUxioIdCard(BuildContext context) {
    final model = gFFI.serverModel;
    final ink = Theme.of(context).textTheme.titleLarge?.color;
    const accent = Color(0xFF3866E9);
    void copyId() {
      Clipboard.setData(ClipboardData(text: model.serverId.text));
      showToast(translate("Copied"));
    }

    return Container(
      margin: const EdgeInsets.fromLTRB(16, 8, 16, 8),
      padding: const EdgeInsets.fromLTRB(16, 14, 10, 14),
      decoration: BoxDecoration(
        color: Theme.of(context).cardColor,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFFE3E8F0)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Text('TU ID',
                  style: TextStyle(
                      fontSize: 11,
                      letterSpacing: 1.2,
                      fontWeight: FontWeight.w600,
                      color: ink?.withOpacity(0.55))),
              const Spacer(),
              Tooltip(
                message: translate("Copy"),
                child: InkWell(
                  borderRadius: BorderRadius.circular(6),
                  onTap: copyId,
                  child: const Padding(
                    padding: EdgeInsets.all(4),
                    child: Icon(Icons.copy_rounded, size: 16, color: accent),
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 4),
          GestureDetector(
            onDoubleTap: copyId,
            child: AnimatedBuilder(
              animation: model.serverId,
              builder: (context, _) => SelectableText(
                model.serverId.text.isEmpty ? '— — —' : model.serverId.text,
                style: TextStyle(
                    fontSize: 24,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0.5,
                    fontFamily: isWindows ? 'Consolas' : 'Menlo',
                    fontFamilyFallback: const ['Consolas', 'Menlo', 'monospace'],
                    color: ink),
              ),
            ),
          ),
          const SizedBox(height: 8),
          Text(
              'Dale este número a tu técnico de Uxio. Cuando se conecte te pediremos que aceptes la conexión.',
              style: TextStyle(
                  fontSize: 12, height: 1.4, color: ink?.withOpacity(0.6))),
        ],
      ),
    );
  }

  buildRightPane(BuildContext context) {"""),
    ]
    for old, new in reps:
        if s.count(old) != 1:
            sys.exit(f'ERROR: no encuentro el bloque esperado en desktop_home_page.dart:\n{old[:80]}…')
        s = s.replace(old, new)
    home.write_text(s, encoding='utf-8')
    print('desktop_home_page.dart: parcheado')

t = es.read_text(encoding='utf-8')
for old, new in [('("Ready", "Listo"),', '("Ready", "Listo para recibir asistencia"),'),
                 ('("Dismiss", "Cancelar"),', '("Dismiss", "Rechazar"),')]:
    if old in t:
        t = t.replace(old, new)
es.write_text(t, encoding='utf-8')
print('es.rs: textos «Listo para recibir asistencia» y «Rechazar» aplicados')
