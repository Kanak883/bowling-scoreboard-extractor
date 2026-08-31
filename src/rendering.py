"""Scoreboard table rendering."""
from src.config import PLAYERS
def render_scoreboard_table(data):
    html = """
    <div class="score-card">
    <table class="score-table">
        <thead>
            <tr>
                <th>Player</th>
                <th>F1</th>
                <th>F2</th>
                <th>F3</th>
                <th>F4</th>
                <th>F5</th>
                <th>TTL</th>
            </tr>
        </thead>
        <tbody>
    """

    for player, frame_count in PLAYERS.items():

        pdata = data["players"][player]

        html += (
            f'<tr><td class="player">{player}</td>'
        )

        for frame_number in range(1, 6):

            if frame_number > frame_count:

                html += (
                    '<td class="missing">—</td>'
                )

                continue

            fdata = (
                pdata["frames"].get(
                    str(frame_number),
                    {},
                )
            )

            roll = fdata.get("roll")
            cumulative = fdata.get("cumulative")

            if roll is None:

                cell = (
                    '<span class="missing">—</span>'
                )

            else:

                cumulative_text = (
                    str(cumulative)
                    if cumulative is not None
                    else "—"
                )

                cumulative_class = (
                    ""
                    if cumulative is not None
                    else "missing"
                )

                cell = (
                    f'<div class="score-roll">{roll}</div>'
                    f'<div class="score-cum {cumulative_class}">'
                    f'{cumulative_text}'
                    f'</div>'
                )

            html += f"<td>{cell}</td>"

        ttl_data = pdata.get("ttl")
        ttl = ttl_data["value"] if ttl_data else None

        html += (
            '<td class="ttl">'
            + (
                str(ttl)
                if ttl is not None
                else "—"
            )
            + "</td></tr>"
        )

    html += """
        </tbody>
    </table>
    </div>
    """

    return html
