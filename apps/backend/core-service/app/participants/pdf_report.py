"""Génération du rapport PDF d'un participant (xhtml2pdf, pur Python)."""
from decimal import Decimal
from io import BytesIO

from xhtml2pdf import pisa


MOIS_NOMS = [
    "", "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
    "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
]


def _safe_str(v) -> str:
    if v is None:
        return ""
    if isinstance(v, Decimal):
        return str(v)
    return str(v)


def build_rapport_html(nom: str, prenom: str, telephone: str | None, email: str | None, nombre_terrains: int, cotisations_rows: list) -> str:
    """Construit le HTML du rapport participant + cotisations."""
    lignes_cotisations = ""
    total_attendu = Decimal("0")
    total_paye = Decimal("0")
    for row in cotisations_rows:
        mois_lib = MOIS_NOMS[row["mois"]] if 1 <= row["mois"] <= 12 else str(row["mois"])
        periode = f"{mois_lib} {row['annee']}"
        montant = row["montant"]
        paye = row["paye"]
        total_attendu += montant
        if paye:
            total_paye += montant
        statut = "Payé" if paye else "Impayé"
        terrain = row.get("numero_terrain") or "-"
        lignes_cotisations += f"""
        <tr>
            <td>{periode}</td>
            <td>{terrain}</td>
            <td style="text-align: right;">{_safe_str(montant)} F</td>
            <td>{statut}</td>
        </tr>"""
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Rapport – {nom} {prenom}</title>
    <style>
        body {{ font-family: sans-serif; font-size: 11pt; margin: 1.5cm; color: #333; }}
        h1 {{ font-size: 16pt; margin-bottom: 0.5em; }}
        .meta {{ margin-bottom: 1.5em; color: #666; }}
        table {{ border-collapse: collapse; width: 100%; margin-top: 1em; }}
        th, td {{ border: 1px solid #ccc; padding: 6px 10px; text-align: left; }}
        th {{ background: #f5f5f5; font-weight: 600; }}
        .totaux {{ margin-top: 1em; font-weight: 600; }}
        /* xhtml2pdf: @page non supporté de la même façon */
    </style>
</head>
<body>
    <h1>Rapport participant</h1>
    <div class="meta">
        <p><strong>{nom} {prenom}</strong></p>
        <p>Téléphone : {_safe_str(telephone) or '—'}</p>
        <p>Email : {_safe_str(email) or '—'}</p>
        <p>Nombre de terrains : {nombre_terrains}</p>
    </div>
    <h2>Cotisations</h2>
    <table>
        <thead>
            <tr>
                <th>Période</th>
                <th>Terrain</th>
                <th>Montant</th>
                <th>Statut</th>
            </tr>
        </thead>
        <tbody>
            {lignes_cotisations}
        </tbody>
    </table>
    <div class="totaux">
        <p>Montant total attendu : {_safe_str(total_attendu)} F</p>
        <p>Montant total payé : {_safe_str(total_paye)} F</p>
    </div>
</body>
</html>"""
    return html


def html_to_pdf(html_content: str) -> bytes:
    """Convertit le HTML en PDF via xhtml2pdf (pur Python, pas de dépendances système)."""
    buffer = BytesIO()
    pisa.CreatePDF(html_content, dest=buffer, encoding="utf-8")
    buffer.seek(0)
    return buffer.getvalue()
