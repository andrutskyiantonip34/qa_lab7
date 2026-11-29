import re

REGEXP = re.compile(
    r'\[\s*\d+\]\s+'
    r'(?P<Interval>\d+\.\d+-\d+\.\d+)\s+sec\s+'
    r'(?P<Transfer>[\d.]+)\s+(?P<Transfer_unit>[KMGT]?)Bytes\s+'
    r'(?P<Bitrate>[\d.]+)\s+(?P<Bitrate_unit>[KMGT]?)bits/sec\s+'
    r'(?P<Retr>\d+)\s+'
    r'(?P<Cwnd>[\d.]+)\s+(?P<Cwnd_unit>[KMGT]?)Bytes'
)
KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')

# Множники для зведення до однакових одиниць:
# Transfer - МБайт, Bitrate - Мбіт/с, Cwnd - КБайт.
_TO_MEGA = {'': 1e-6, 'K': 1e-3, 'M': 1.0, 'G': 1e3, 'T': 1e6}
_TO_KILO = {'': 1e-3, 'K': 1.0, 'M': 1e3, 'G': 1e6, 'T': 1e9}


def parser(output):
    result = []
    for match in REGEXP.finditer(output or ''):
        g = match.groupdict()
        transfer = float(g['Transfer']) * _TO_MEGA[g['Transfer_unit']]
        bitrate = float(g['Bitrate']) * _TO_MEGA[g['Bitrate_unit']]
        cwnd = float(g['Cwnd']) * _TO_KILO[g['Cwnd_unit']]
        result.append({
            'Interval': g['Interval'],
            'Transfer': round(transfer, 2),
            'Bitrate': round(bitrate, 2),
            'Retr': float(g['Retr']),
            'Cwnd': round(cwnd, 2),
        })
    return result
